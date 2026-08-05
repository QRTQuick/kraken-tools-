#!/usr/bin/env bash
# Convenience launcher for Kraken Tools (from source).
set -euo pipefail
cd "$(dirname "$0")"

# Prefer a local venv if one exists, else use the system python.
if [[ -d ".venv" ]]; then
  source .venv/bin/activate
fi

exec python3 -m kraken "$@"
