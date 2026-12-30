#!/usr/bin/env bash
# Keep the original entry point. Use only the Python standard library.
set -euo pipefail
exec python3 -IB "$(dirname "$0")/install.py" "$@"
