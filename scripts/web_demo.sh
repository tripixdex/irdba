#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(python - <<'PY'
from src.utils.paths import ROOT_DIR
print(ROOT_DIR)
PY
)"
export PYTHONPATH="${ROOT_DIR}:${ROOT_DIR}/src"

echo "IRDBA Web UI demo (browser)"
echo "Working directory: ${ROOT_DIR}"
echo "Starting Streamlit..."
echo "If browser does not open, use: http://localhost:8501"

streamlit run webui/app.py
