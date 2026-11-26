#!/bin/bash
set -ex

# conda dist name must be "pyvis" so pip-based deps (e.g. sespy: pyvis>=0.3) resolve;
# PyPI keeps "pyvis-optimized" because "pyvis" there belongs to upstream.
sed -i 's/^name = "pyvis-optimized"/name = "pyvis"/' pyproject.toml

python -m pip install . -vv --no-deps --no-build-isolation

# Copy examples and notebooks to share directory
SHARE_DIR="${PREFIX}/share/pyvis"
mkdir -p "${SHARE_DIR}/examples" "${SHARE_DIR}/notebooks"
cp examples/*.py "${SHARE_DIR}/examples/"
cp notebooks/*.ipynb notebooks/*.csv notebooks/*.dot "${SHARE_DIR}/notebooks/"
