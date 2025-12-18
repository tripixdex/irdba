#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(python - <<'PY'
from src.utils.paths import ROOT_DIR
print(ROOT_DIR)
PY
)"
export PYTHONPATH="${ROOT_DIR}:${ROOT_DIR}/src"

echo "IRDBA demo runner"
echo "Working directory: ${ROOT_DIR}"

python - <<'PY'
from src.runtime.demo_runner import run_demo

run_demo()
PY

echo
echo "Demo completed successfully."
