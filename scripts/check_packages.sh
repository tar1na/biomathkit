#!/usr/bin/env bash
# Install the exact reviewed wheel and source artifact in isolated environments.
set -euo pipefail
where=$(cd "$1" && pwd)
python_version=$2
root=$(pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
for mode in base api mcp api,mcp,optimization source; do
  uv venv --python "$python_version" "$mode"
  bin="$tmp/$mode/bin"
  case "$mode" in
    base) uv pip install --python "$bin/python" "$where"/biomathkit-*.whl ;;
    source) uv pip install --python "$bin/python" "$where"/biomathkit-*.tar.gz ;;
    *) wheel=$(echo "$where"/biomathkit-*.whl)
       uv pip install --python "$bin/python" "$wheel[$mode]" ;;
  esac
  args=()
  if [[ "$mode" == *api* ]]; then args+=(api); fi
  if [[ "$mode" == *mcp* ]]; then args+=(mcp); fi
  if [[ "$mode" == *optimization* ]]; then args+=(optimization); fi
  "$bin/python" -I "$root/scripts/installed.py" ${args[@]+"${args[@]}"}
done
