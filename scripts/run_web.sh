#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(python - <<'PY'
from src.utils.paths import ROOT_DIR
print(ROOT_DIR)
PY
)"
export PYTHONPATH="${ROOT_DIR}:${ROOT_DIR}/src"

if ! python - <<'PY'
import importlib.util
missing = [pkg for pkg in ("streamlit", "pandas") if importlib.util.find_spec(pkg) is None]
if missing:
    raise SystemExit(1)
PY
then
  echo "Missing dependencies. Run: pip install -r requirements.txt"
  exit 1
fi

echo "IRDBA Web UI"
echo "Working directory: ${ROOT_DIR}"
echo "Starting Streamlit..."
echo "Open: http://localhost:8501"

streamlit run webui/app.py
