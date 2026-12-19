#!/bin/sh
set -eu
here=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
base="$here"
if [ -f "$here/../run" ]; then base="$here/.."; fi
export UV_PROJECT_ENVIRONMENT="$base/.venv"
if command -v uv >/dev/null 2>&1; then
  runner=uv
else
  runner="$base/.runner/bin/uv"
  if [ ! -x "$runner" ]; then
    python3 -m venv "$base/.runner"
    "$base/.runner/bin/python" -m pip install --disable-pip-version-check uv==0.14.0 >&2
  fi
fi
if [ "${1:-}" = test ]; then
  exec "$runner" run --project "$here" --frozen python -m pytest -q "$here/checks.py" "$here/test_plugin.py"
fi
exec "$runner" run --project "$here" --frozen python "$here/main.py" "$@"
