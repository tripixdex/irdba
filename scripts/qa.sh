#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="$ROOT_DIR:$ROOT_DIR/src"

echo "== 1) Unit/Integration tests =="
pytest --maxfail=1 --disable-warnings

echo
echo "== 2) Demo (end-to-end CLI pipeline) =="
bash scripts/demo.sh

echo
echo "== 3) Coverage report (HTML) =="
pytest --cov=src --cov-report=term-missing --cov-report=html

echo
echo "OK. Open coverage:"
echo "  open htmlcov/index.html"
