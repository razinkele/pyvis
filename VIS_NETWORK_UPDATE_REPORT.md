# vis-network Version Report

**Last checked**: 2026-12-25
**Bundled version**: **10.3.7** (`pyvis/vis_config.py` → `VIS_NETWORK_VERSION`), since pyvis 5.1.3
**Latest on npm**: **10.3.7** (2026-12-23), up to date

## Bundled releases since 10.1.2

| Version | Date | Change | Relevance to pyvis |
|---------|------|--------|--------------------|
| 10.3.7 | 2026-12-23 | Import multiline text labels from Graphviz decision trees (visjs#2638) | `from_DOT()`: HTML-like labels with only text and `<br/>`; other tags still fail to parse |
| 10.3.6 | 2026-12-23 | Handle `dir`, `arrowhead` and `arrowtail` like Graphviz (visjs#2639) | `from_DOT()`; breaking: `arrowtail` without `dir` no longer draws a tail arrow |
| 10.3.5 | 2026-12-23 | Keep the edges declared in subgraphs (visjs#2640) | `from_DOT()`: these edges were silently dropped. All three are covered by `TestDOTGraphvizParity` in `pyvis/tests/test_html.py`. |
| 10.3.4 | 2026-12-22 | Avoid recursive expansion in default node labels (visjs#2632) | `from_DOT()` |
| 10.3.3 | 2026-12-22 | Keep the node name when a node has an `id` attribute (visjs#2629) | `from_DOT()`; breaking for JavaScript that looks nodes up by that `id`. The minified JS contains `{#`, which broke `in_line` mode until pyvis inserted the files verbatim with `include_raw()`. |
| 10.3.2 | 2026-12-22 | Ignore support nodes of dynamic edges (visjs#2630) | Hierarchical layouts |
| 10.3.1 | 2026-12-20 | Missing nodes and labels in network click items (visjs#2623) | Click events |
| 10.3.0 | 2026-12-19 | Add the `labelPosition` edge option (visjs#2620) | New edge option |
| 10.2.0 | 2026-12-18 | Configurable edge style while adding an edge (visjs#2616) | New manipulation option |
| 10.1.7 | 2026-12-09 | Replace `\N` in node labels with the node name (visjs#2604) | `from_DOT()`: Graphviz writes `node [label="\N"]` by default |
| 10.1.6 | 2026-12-08 | Release the camera lock when the focused node is removed (visjs#2603) | `focus()` |
| 10.1.5 | 2026-11-08 | Parse escaped quotes in DOT strings (visjs#2563) | `from_DOT()`; covered by `TestDOTEscapedQuotes` in `pyvis/tests/test_html.py` |
| 10.1.4 | 2026-10-27 | Finish a pending view animation before starting a new one (visjs#2546) | Animated `fit()`/`focus()`/`move_to()` and the Shiny search box |
| 10.1.3 | 2026-10-25 | npm trusted publishing | None at runtime |

## How the version is wired

Everything except the integrity hashes derives from `VIS_NETWORK_VERSION` in
`pyvis/vis_config.py`:

- Local/inline assets: `pyvis/templates/lib/vis-<version>/vis-network.min.{js,css}`
  (directory name from `LOCAL_LIB_DIR`; packaged via the `templates/lib/**/*` glob).
- Remote assets: `https://unpkg.com/vis-network@<version>/...`
  (`VIS_JS_UNPKG`, `VIS_CSS_UNPKG`, `VIS_ESM_UNPKG`).
- Shiny `HTMLDependency` for vis-network (`pyvis/shiny/wrapper.py`).

`VIS_JS_SRI` and `VIS_CSS_SRI` are set by hand. A test recomputes them from the
bundled files and fails if they are stale.

## Upgrade procedure

1. Check the release notes: <https://github.com/visjs/vis-network/releases>.
2. Download the npm tarball and verify it against the registry's `dist.integrity`
   (sha512) before using it:
   ```bash
   curl -s https://registry.npmjs.org/vis-network/X.Y.Z | python -c "import json,sys;d=json.load(sys.stdin)['dist'];print(d['tarball'],d['integrity'])"
   ```
3. `git mv pyvis/templates/lib/vis-OLD pyvis/templates/lib/vis-X.Y.Z` and copy in
   `package/dist/vis-network.min.js` and `package/styles/vis-network.min.css`
   from the tarball (the bundled files are byte-identical to these).
4. Set `VIS_NETWORK_VERSION = "X.Y.Z"` and update `VIS_JS_SRI` and `VIS_CSS_SRI`
   (sha384) in `pyvis/vis_config.py`:
   ```bash
   openssl dgst -sha384 -binary vis-network.min.js | openssl base64 -A
   ```
5. Run the full suite **including** the browser tests (`test_html.py`,
   `test_bindings_js.py`, `test_shiny_e2e.py`).
6. Add a CHANGELOG entry.
