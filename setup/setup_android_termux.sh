#!/data/data/com.termux/files/usr/bin/bash
# Lorapok Portable AI Studio — Android (Termux) Setup & Launcher
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
UI_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
PORT="${LP_PORT:-8765}"

echo "=== Lorapok Portable AI Studio (Android / Termux) ==="
if ! command -v python3 >/dev/null 2>&1 && ! command -v python >/dev/null 2>&1; then
  echo "Installing Python in Termux..."
  pkg update -y && pkg install -y python
fi

PY_BIN="$(command -v python3 || command -v python)"
echo "Note: Video Gen is automatically disabled on Android for stability."
echo "Tip: Paste a Colab Cloudflare Tunnel URL into Settings for fast GPU chat/image gen."
echo "Starting studio at http://127.0.0.1:$PORT/ ..."
cd "$UI_DIR"
exec "$PY_BIN" server.py "$PORT"
