"""Regressions for findings in docs/CODE_REVIEW_2026-09-05.md."""
import pytest

from pyvis.network import Network


class TestGenerateHtmlInputs:
    def test_physics_false_bool_renders(self):
        net = Network()
        net.add_node(1)
        net.set_options({"physics": False})
        html = net.generate_html()
        assert "mynetwork" in html

    def test_physics_true_bool_renders(self):
        net = Network()
        net.add_node(1)
        net.set_options({"physics": True})
        assert net.generate_html()

    def test_numeric_title_renders(self):
        net = Network()
        net.add_node(1, title=42)
        assert net.generate_html()


class TestNotebookTemplate:
    def test_write_html_notebook_without_prep(self, tmp_path):
        net = Network()
        net.add_node(1)
        out = tmp_path / "nb.html"
        net.write_html(str(out), notebook=True)
        assert out.read_text(encoding="utf-8").strip()


class TestFromNxNumpy:
    def test_numpy_int_attributes_are_kept(self):
        np = pytest.importorskip("numpy")
        nx = pytest.importorskip("networkx")
        g = nx.Graph()
        g.add_node("a", size=np.int64(20), level=np.int32(1), value=np.float32(0.5))
        g.add_node("b")
        g.add_edge("a", "b", weight=np.float64(2.0))
        net = Network()
        net.from_nx(g)
        node = next(n for n in net.nodes if n["id"] == "a")
        assert node["size"] == 20.0
        assert node["level"] == 1 and isinstance(node["level"], int)
        assert node["value"] == pytest.approx(0.5)
        assert net.edges[0]["width"] == 2.0

    def test_list_attribute_with_numpy_ints_is_coerced(self):
        np = pytest.importorskip("numpy")
        nx = pytest.importorskip("networkx")
        g = nx.Graph()
        g.add_node("a", tags=[np.int64(1), np.int64(2)])
        g.add_node("b")
        net = Network()
        net.from_nx(g)
        node = next(n for n in net.nodes if n["id"] == "a")
        assert node["tags"] == [1, 2]
        assert all(isinstance(t, int) for t in node["tags"])

    def test_dict_attribute_with_numpy_value_is_coerced(self):
        np = pytest.importorskip("numpy")
        nx = pytest.importorskip("networkx")
        g = nx.Graph()
        g.add_node("a", meta={"x": np.int64(3)})
        g.add_node("b")
        net = Network()
        net.from_nx(g)
        node = next(n for n in net.nodes if n["id"] == "a")
        assert node["meta"] == {"x": 3}
        assert isinstance(node["meta"]["x"], int)

    def test_nested_list_inside_dict_is_coerced(self):
        np = pytest.importorskip("numpy")
        nx = pytest.importorskip("networkx")
        g = nx.Graph()
        g.add_node("a", meta={"values": [np.int64(1), np.float64(2.5)]})
        g.add_node("b")
        net = Network()
        net.from_nx(g)
        node = next(n for n in net.nodes if n["id"] == "a")
        assert node["meta"] == {"values": [1, 2.5]}
        assert isinstance(node["meta"]["values"][0], int)
        assert isinstance(node["meta"]["values"][1], float)

    def test_truly_unserializable_attribute_still_dropped(self):
        nx = pytest.importorskip("networkx")
        g = nx.Graph()
        g.add_node("a", handle=object())
        g.add_node("b")
        net = Network()
        with pytest.warns(UserWarning, match="not JSON-serializable"):
            net.from_nx(g)
        node = next(n for n in net.nodes if n["id"] == "a")
        assert "handle" not in node

    def test_bool_attribute_stays_bool(self):
        nx = pytest.importorskip("networkx")
        g = nx.Graph()
        g.add_node("a", active=True)
        g.add_node("b")
        net = Network()
        net.from_nx(g)
        node = next(n for n in net.nodes if n["id"] == "a")
        assert node["active"] is True

    def test_self_referential_list_is_dropped_not_crashed(self):
        nx = pytest.importorskip("networkx")
        cyclic = []
        cyclic.append(cyclic)
        g = nx.Graph()
        g.add_node("a", loop=cyclic)
        g.add_node("b")
        net = Network()
        with pytest.warns(UserWarning, match="not JSON-serializable"):
            net.from_nx(g)
        node = next(n for n in net.nodes if n["id"] == "a")
        assert "loop" not in node

    def test_self_referential_dict_is_dropped_not_crashed(self):
        nx = pytest.importorskip("networkx")
        cyclic = {}
        cyclic["self"] = cyclic
        g = nx.Graph()
        g.add_node("a", loop=cyclic)
        g.add_node("b")
        net = Network()
        with pytest.warns(UserWarning, match="not JSON-serializable"):
            net.from_nx(g)
        node = next(n for n in net.nodes if n["id"] == "a")
        assert "loop" not in node

    def test_dict_attribute_with_tuple_key_is_dropped(self):
        nx = pytest.importorskip("networkx")
        g = nx.Graph()
        g.add_node("a", meta={(1, 2): "v"})
        g.add_node("b")
        net = Network()
        with pytest.warns(UserWarning, match="not JSON-serializable"):
            net.from_nx(g)
        node = next(n for n in net.nodes if n["id"] == "a")
        assert "meta" not in node

    def test_dag_shared_inner_list_is_not_mistaken_for_cycle(self):
        nx = pytest.importorskip("networkx")
        np = pytest.importorskip("numpy")
        shared = [np.int64(1), np.int64(2)]
        g = nx.Graph()
        g.add_node("a", left=shared, right=shared)
        g.add_node("b")
        net = Network()
        net.from_nx(g)
        node = next(n for n in net.nodes if n["id"] == "a")
        assert node["left"] == [1, 2]
        assert node["right"] == [1, 2]

    def test_dict_with_int_and_bool_keys_passes_through(self):
        nx = pytest.importorskip("networkx")
        g = nx.Graph()
        g.add_node("a", meta={2: "two", False: "no"})
        g.add_node("b")
        net = Network()
        net.from_nx(g)
        node = next(n for n in net.nodes if n["id"] == "a")
        assert node["meta"] == {2: "two", False: "no"}


class TestOptionsArgument:
    def test_add_node_accepts_plain_dict(self):
        net = Network()
        net.add_node(1, options={"size": 40, "color": "red"})
        assert net.node_map[1]["size"] == 40
        assert net.node_map[1]["color"] == "red"

    def test_add_edge_accepts_plain_dict(self):
        net = Network()
        net.add_nodes([1, 2])
        net.add_edge(1, 2, options={"width": 3})
        assert net.edges[0]["width"] == 3

    def test_add_node_rejects_other_types(self):
        net = Network()
        with pytest.raises(TypeError):
            net.add_node(1, options="size=40")

    def test_typed_options_get_network_font_color(self):
        from pyvis.types import NodeOptions
        net = Network(font_color="white")
        net.add_node(1, options=NodeOptions(size=10))
        assert net.node_map[1]["font"]["color"] == "white"


class TestLocalResources:
    def test_lib_is_written_beside_output(self, tmp_path):
        out_dir = tmp_path / "reports" / "q3"
        out_dir.mkdir(parents=True)
        net = Network(cdn_resources="local")
        net.add_node(1)
        net.write_html(str(out_dir / "graph.html"))
        assert (out_dir / "lib" / "bindings" / "utils.js").exists()
        assert (out_dir / "lib" / "tom-select" / "tom-select.css").exists()
        assert not (tmp_path / "lib").exists()

    def test_lib_is_refreshed_when_stale(self, tmp_path):
        net = Network(cdn_resources="local")
        net.add_node(1)
        net.write_html(str(tmp_path / "a.html"))
        stale = tmp_path / "lib" / "bindings" / "utils.js"
        stale.write_text("stale", encoding="utf-8")
        net.write_html(str(tmp_path / "a.html"))
        assert stale.read_text(encoding="utf-8") != "stale"


class TestSmallCoreFixes:
    def test_from_dot_reads_utf8(self, tmp_path):
        p = tmp_path / "g.dot"
        p.write_text('digraph { "žuvis" -> "kranto" }', encoding="utf-8")
        net = Network()
        net.from_DOT(str(p))
        assert "žuvis" in net.dot_lang

    def test_get_network_json_is_isolated(self):
        # only keys in network._SAFE_TOMSELECT_KEYS survive the constructor; maxOptions is one
        net = Network(select_node_options={"maxOptions": 3}, filter_exclude=["x"])
        net.add_node(1, font={"color": "red"})
        data = net.get_network_json()
        data["nodes"][0]["font"]["color"] = "blue"
        data["select_node_options"]["maxOptions"] = 99
        data["filter_exclude"].append("y")
        assert net.node_map[1]["font"]["color"] == "red"
        assert net.select_node_options == {"maxOptions": 3}
        assert net.filter_exclude == ["x"]

    def test_add_nodes_typed_options_not_shared(self):
        from pyvis.types import NodeOptions
        net = Network()
        net.add_nodes([1, 2], options=NodeOptions(font={"size": 10}))
        net.node_map[1]["font"]["size"] = 99
        assert net.node_map[2]["font"]["size"] == 10

    def test_undirected_edge_key_mixed_id_types(self):
        """L3: sorted(key=str) gives the same string for 1 and '1', so the
        tuple order depends on input order and the reverse edge is not
        detected as a duplicate."""
        net = Network()
        net.add_node(1)
        net.add_node("1")
        net.add_edge(1, "1")
        net.add_edge("1", 1)        # same undirected edge, must be ignored
        assert len(net.edges) == 1

    def test_from_nx_reserved_keys_do_not_collide(self):
        """L4: nx attribute names that shadow add_node parameters must be stripped."""
        nx = pytest.importorskip("networkx")
        g = nx.Graph()
        g.add_node("a", options={"ignored": True}, n_id="bogus", size=10)
        net = Network()
        net.from_nx(g)          # before the fix: TypeError, multiple values for argument 'n_id'
        assert net.node_map["a"]["id"] == "a"
        assert "ignored" not in net.node_map["a"] and "n_id" not in net.node_map["a"]
        assert net.node_map["a"]["size"] == 10.0

    def test_from_nx_preserves_per_node_font_color(self):
        """A per-node font_color attribute must survive from_nx (both the edge
        loop and the isolates loop) instead of being filtered out."""
        nx = pytest.importorskip("networkx")
        g = nx.Graph()
        g.add_node("a", font_color="red")
        g.add_edge("a", "b")            # "a" goes through the edge loop
        g.add_node("lonely", font_color="green")    # isolates loop
        net = Network(font_color="blue")
        net.from_nx(g)
        assert net.node_map["a"]["font"]["color"] == "red"
        assert net.node_map["lonely"]["font"]["color"] == "green"
        # a node without the attribute still inherits the network default
        assert net.node_map["b"]["font"]["color"] == "blue"

    def test_add_node_font_color_kwarg_overrides_network_default(self):
        net = Network(font_color="blue")
        net.add_node(1, font_color="red")
        net.add_node(2)
        assert net.node_map[1]["font"]["color"] == "red"
        assert net.node_map[2]["font"]["color"] == "blue"

    def test_add_nodes_accepts_group(self):
        net = Network()
        net.add_nodes([1, 2], group=["g1", "g2"])
        assert net.node_map[2]["group"] == "g2"

    def test_to_json_roundtrip(self):
        import json
        net = Network()
        net.add_node(1)
        data = json.loads(net.to_json())          # jsonpickle of the instance __dict__
        assert data["py/object"] == "pyvis.network.Network"
        assert "node_map" in data

    def test_invalid_cdn_resources_rejected(self):
        with pytest.raises(ValueError):
            Network(cdn_resources="bad")

    def test_set_group_rejects_invalid_color(self):
        net = Network()
        with pytest.raises(ValueError, match="Invalid CSS color"):
            net.set_group("g", color="not a color;")

    def test_set_template_dir_renders_custom_template(self, tmp_path):
        (tmp_path / "t.html").write_text("CUSTOM {{ nodes|length }}", encoding="utf-8")
        net = Network()
        net.add_node(1)
        net.set_template_dir(str(tmp_path), "t.html")
        assert net.generate_html() == "CUSTOM 1"


class TestExamples:
    def test_edge_attribute_example_runs(self, tmp_path, no_browser, monkeypatch):
        import runpy
        from pathlib import Path
        example = Path(__file__).resolve().parents[2] / "examples" / "edge_attribute_editing_example.py"
        monkeypatch.chdir(tmp_path)  # the example writes its HTML to the cwd
        runpy.run_path(str(example), run_name="__main__")
        assert (tmp_path / "edge_attribute_editing_example.html").exists()


class TestNotebookExtra:
    def test_show_notebook_without_ipython_gives_clear_error(self, monkeypatch, tmp_path):
        import builtins
        real_import = builtins.__import__

        def fake_import(name, *a, **k):
            if name.startswith("IPython"):
                raise ImportError("no IPython")
            return real_import(name, *a, **k)

        monkeypatch.setattr(builtins, "__import__", fake_import)
        net = Network()
        net.add_node(1)
        with pytest.raises(ImportError, match=r"pyvis-optimized\[notebook\]"):
            net.show(str(tmp_path / "x.html"), notebook=True)


# --- 2026-10-23 consistency review --------------------------------------------

from pyvis.types import NodeOptions, Font  # noqa: E402


@pytest.mark.parametrize("adder", [
    lambda n: n.add_node(1, font={"color": "red"}),
    lambda n: n.add_node(1, options={"font": {"color": "red"}}),
    lambda n: n.add_nodes([1], options=NodeOptions(font=Font(color="red"))),
    lambda n: n.add_nodes([1], options=[NodeOptions(font=Font(color="red"))]),
])
def test_node_font_color_beats_network_default_on_every_path(adder):
    net = Network(font_color="blue")
    adder(net)
    assert net.node_map[1]["font"]["color"] == "red"


def test_per_node_font_color_beats_font_dict():
    net = Network(font_color="blue")
    net.add_node(1, font={"color": "red"}, font_color="green")
    assert net.node_map[1]["font"]["color"] == "green"


def test_font_color_inside_options_dict_is_applied():
    net = Network()
    net.add_node(1, options={"font_color": "green"})
    assert "font_color" not in net.node_map[1]
    assert net.node_map[1]["font"]["color"] == "green"


@pytest.mark.parametrize("kw", [{"font": "14px arial"}, {"options": {"font": "14px arial"}}])
def test_string_font_kept_on_every_path(kw):
    net = Network(font_color="blue")
    net.add_node(1, **kw)
    assert net.node_map[1]["font"] == "14px arial"


def test_string_font_with_per_node_color_warns():
    net = Network()
    with pytest.warns(UserWarning, match="font_color.*ignored"):
        net.add_node(1, font="14px arial", font_color="red")
    assert net.node_map[1]["font"] == "14px arial"


def test_add_node_does_not_mutate_caller_font():
    f = {"color": "red"}
    Network(font_color="blue").add_node(1, font=f)
    assert f == {"color": "red"}


def test_set_group_reaches_options_without_mutating_self_options():
    net = Network()
    net.set_group("g", color="red", shape="box")
    opts = net.get_network_data()[5]
    assert opts["groups"]["g"] == {"color": "red", "shape": "box"}
    assert "groups" not in net.options
    assert '"shape": "box"' in net.generate_html()


def test_explicit_options_groups_win_per_key():
    net = Network()
    net.set_group("g", color="red", size=30)
    net.set_options({"groups": {"g": {"color": "blue"}}})
    g = net.get_network_data()[5]["groups"]["g"]
    assert g == {"shape": "dot", "color": "blue", "size": 30}


def test_group_node_keeps_group_style_and_network_font():
    net = Network(font_color="white")
    net.set_group("g", color="red")
    net.add_node(1, group="g")
    assert "shape" not in net.node_map[1] and "color" not in net.node_map[1]
    assert net.get_network_data()[5]["groups"]["g"]["shape"] == "dot"
    assert net.node_map[1]["font"]["color"] == "white"


def test_plain_node_still_defaults_to_dot():
    net = Network()
    net.add_node(1)
    assert net.node_map[1]["shape"] == "dot"


def test_update_node_accepts_dict_options():
    net = Network()
    net.add_node(1)
    net.update_node(1, options={"color": "red"})
    assert net.node_map[1]["color"] == "red"


def test_update_edge_accepts_dict_options():
    net = Network()
    net.add_nodes([1, 2])
    net.add_edge(1, 2)
    net.update_edge(1, 2, options={"width": 4})
    assert net.edges[0]["width"] == 4


def test_update_node_rejects_bad_options_type():
    net = Network()
    net.add_node(1)
    with pytest.raises(TypeError):
        net.update_node(1, options=[("color", "red")])


def test_add_edge_does_not_mutate_caller_options():
    o = {"color": {"color": "red"}}
    net = Network()
    net.add_nodes([1, 2])
    net.add_edge(1, 2, options=o)
    net.edges[0]["color"]["color"] = "x"
    assert o == {"color": {"color": "red"}}


def test_from_nx_edge_options_attr_stripped():
    import networkx as nx
    g = nx.Graph()
    g.add_edge(1, 2, weight=3, options={"color": "red"})
    net = Network()
    net.from_nx(g)
    assert net.edges[0]["width"] == 3 and "options" not in net.edges[0]


def test_show_defaults_to_constructor_notebook_flag(tmp_path, monkeypatch):
    calls = {}
    net = Network(notebook=False)
    monkeypatch.setattr(net, "write_html", lambda name, **kw: calls.update(kw))
    net.show(str(tmp_path / "x.html"))
    assert calls.get("notebook", False) is False and calls.get("open_browser") is True


def test_get_network_json_warns_for_dot(tmp_path):
    dot = tmp_path / "g.dot"
    dot.write_text("digraph { a -> b }", encoding="utf-8")
    net = Network()
    net.from_DOT(str(dot))
    with pytest.warns(UserWarning, match="DOT"):
        net.get_network_json()


def test_legend_step_args_deprecated():
    net = Network()
    with pytest.warns(DeprecationWarning, match="step_x"):
        net.add_legend(step_x=50)


def test_edge_attribute_edit_warns_when_manipulation_disabled():
    net = Network(edge_attribute_edit=True)
    net.set_options({"manipulation": {"enabled": False}})
    with pytest.warns(UserWarning, match="manipulation"):
        net.generate_html()


@pytest.mark.parametrize("arrows,start,end", [("to", False, True), ("from", True, False), ("both", True, True)])
def test_legend_edge_arrowheads(arrows, start, end):
    net = Network()
    net.add_legend(add_edges=[{"label": "x", "arrows": arrows}])
    html = net.generate_html()
    assert ('points="5,10 10,7 10,13"' in html) is start
    assert ('points="55,10 50,7 50,13"' in html) is end


def test_update_node_font_color_applied_and_copied():
    net = Network(font_color="white")
    net.add_node(1)
    net.update_node(1, font_color="red")
    assert "font_color" not in net.node_map[1]
    assert net.node_map[1]["font"]["color"] == "red"
    net.update_node(1, options={"font_color": "green"})
    assert "font_color" not in net.node_map[1]
    assert net.node_map[1]["font"]["color"] == "green"
    shared = {"color": "blue", "size": 9}
    net.update_node(1, font=shared)
    net.node_map[1]["font"]["size"] = 1
    assert shared == {"color": "blue", "size": 9}


def test_show_warns_in_jupyter_kernel_when_notebook_unset(tmp_path, monkeypatch):
    import sys
    import types
    monkeypatch.setitem(sys.modules, "ipykernel", types.ModuleType("ipykernel"))
    net = Network()
    monkeypatch.setattr(net, "write_html", lambda name, **kw: None)
    with pytest.warns(UserWarning, match="notebook=True"):
        net.show(str(tmp_path / "x.html"))


class TestColorWithGroup:
    """vis-network lets node options override group options. An explicit node
    colour is therefore kept for a grouped node (it overrides the group for
    that node); only add_node's *default* colour is dropped, so it cannot mask
    the group's colour. group=None is no group."""

    def test_explicit_color_with_group_is_kept(self, recwarn):
        net = Network()
        net.add_node(1, color="#ff0000", group="g")
        assert net.node_map[1]["color"] == "#ff0000"
        assert net.node_map[1]["group"] == "g"
        assert not [w for w in recwarn if "ignored" in str(w.message)]

    def test_default_color_is_dropped_for_grouped_node(self):
        net = Network()
        net.add_node(1, group="g")
        assert "color" not in net.node_map[1]

    def test_keyword_and_typed_paths_agree(self):
        from pyvis.types import NodeOptions
        kw, typed = Network(), Network()
        kw.add_node(1, color="#ff0000", group="g")
        typed.add_node(1, options=NodeOptions(color="#ff0000", group="g"))
        assert kw.node_map[1]["color"] == typed.node_map[1]["color"] == "#ff0000"

    def test_add_nodes_explicit_colors_with_groups_are_kept(self):
        net = Network()
        net.add_nodes([1, 2], color=["#ff0000", "#00ff00"], group=["g", "h"])
        assert net.node_map[1]["color"] == "#ff0000"
        assert net.node_map[2]["color"] == "#00ff00"

    def test_group_without_color_does_not_warn(self, recwarn):
        Network().add_node(1, group="g")
        assert not [w for w in recwarn if "ignored" in str(w.message)]

    def test_default_color_with_group_does_not_warn(self, recwarn):
        # add_nodes() passes the default colour for every node.
        Network().add_nodes([1, 2], group=["g", "h"])
        assert not [w for w in recwarn if "ignored" in str(w.message)]

    def test_group_none_keeps_color(self, recwarn):
        net = Network()
        net.add_node(1, color="#ff0000", group=None)
        assert net.node_map[1]["color"] == "#ff0000"
        assert "group" not in net.node_map[1]
        assert not [w for w in recwarn if "ignored" in str(w.message)]


def test_color_none_with_group_does_not_warn(recwarn):
    Network().add_node(1, color=None, group="g")
    assert not [w for w in recwarn if "ignored" in str(w.message)]


def test_notebook_iframe_applies_calc_dimensions_as_css(tmp_path):
    """IPython's IFrame writes width/height as HTML attributes, which cannot
    express calc(); the dimensions must also be set as CSS on the frame."""
    pytest.importorskip("IPython")
    net = Network(height="calc(100vh - 40px)", width="100%")
    net.add_node(1)
    html = net.show(str(tmp_path / "nb.html"), notebook=True)._repr_html_()
    assert 'style="width: 100%; height: calc(100vh - 40px);"' in html


class TestInlineAssets:
    """in_line mode embeds bundled assets verbatim, not as Jinja templates."""

    def test_vis_network_embedded_verbatim(self):
        from pathlib import Path
        from pyvis import vis_config
        lib = Path(vis_config.__file__).parent / "templates"
        net = Network(cdn_resources="in_line", select_menu=True)
        net.add_node(1)
        html = net.generate_html()
        for asset in (
            vis_config.VIS_JS_LOCAL,
            vis_config.VIS_CSS_LOCAL,
            "lib/bindings/utils.js",
            "lib/tom-select/tom-select.complete.min.js",
            "lib/tom-select/tom-select.css",
        ):
            assert (lib / asset).read_text(encoding="utf-8") in html, asset

    def test_jinja_markers_in_asset_with_custom_template(self, tmp_path):
        code = "var a='{# {% {{ <&>';"
        (tmp_path / "asset.js").write_text(code, encoding="utf-8")
        (tmp_path / "custom.html").write_text(
            "<script>{{ include_raw('asset.js') }}</script>", encoding="utf-8"
        )
        net = Network()
        net.set_template(str(tmp_path / "custom.html"))
        assert net.generate_html() == f"<script>{code}</script>"


class TestTemplateSwitchAfterPrepNotebook:
    """Changing the template drops the one cached by prep_notebook()."""

    @pytest.mark.parametrize("setter", ["set_template", "set_template_dir"])
    def test_notebook_uses_new_template(self, tmp_path, setter):
        (tmp_path / "custom.html").write_text("custom template", encoding="utf-8")
        net = Network(notebook=True, cdn_resources="remote")
        net.prep_notebook()
        if setter == "set_template":
            net.set_template(str(tmp_path / "custom.html"))
        else:
            net.set_template_dir(str(tmp_path), "custom.html")
        assert net.generate_html(notebook=True) == "custom template"
