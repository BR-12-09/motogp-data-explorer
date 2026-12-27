#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
year="${1:-2025}"
.venv/bin/python -m ProjMotoGP.refresh --year "$year"
.venv/bin/python app.py --live --year "$year"
