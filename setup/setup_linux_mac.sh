#!/usr/bin/env bash
# Lorapok Portable AI Studio — Automated Linux / macOS Setup & Launcher
# Usage:
#   ./setup_linux_mac.sh               # Check env, register Ollama model if needed, launch studio
#   ./setup_linux_mac.sh --with-comfyui  # Also install ComfyUI on a spacious disk & symlink USB models

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
UI_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
LLM_DIR="$(cd "$UI_DIR/../Portable_Uncensored_LLM" 2>/dev/null && pwd || true)"
PORT="${LP_PORT:-8765}"
WITH_COMFY=0

for arg in "$@"; do
  case "$arg" in
    --with-comfyui) WITH_COMFY=1 ;;
    -h|--help)
      echo "Usage: $0 [--with-comfyui]"
      exit 0
      ;;
  esac
done

echo "=== Lorapok Portable AI Studio (Linux/macOS Setup) ==="
echo "UI Dir: $UI_DIR"

if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 is required. Install Python 3 and re-run."
  exit 1
fi
echo "Python: $(python3 --version)"

# GPU / Disk diagnostics
if command -v nvidia-smi >/dev/null 2>&1; then
  echo "GPU: $(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -n1)"
else
  echo "GPU: None detected (CPU mode). For fast Image/Video Gen, use setup/colab_comfyui.ipynb."
fi

# Ollama check & optional model registration
if command -v ollama >/dev/null 2>&1; then
  if ! ollama list 2>/dev/null | grep -q "dolphin-local"; then
    if [[ -n "$LLM_DIR" && -f "$LLM_DIR/Modelfile" ]]; then
      echo "Registering dolphin-local in Ollama from $LLM_DIR/Modelfile..."
      (cd "$LLM_DIR" && ollama create dolphin-local -f Modelfile) || echo "WARN: Could not create dolphin-local (is ollama serve running?)"
    fi
  else
    echo "Ollama model dolphin-local: OK"
  fi
else
  echo "Ollama: not installed (optional; install from https://ollama.com for local chat)"
fi

# Optional ComfyUI install (--with-comfyui)
if [[ "$WITH_COMFY" -eq 1 ]]; then
  if [[ -d "/mnt/NewVolume" ]]; then
    DEFAULT_COMFY="/mnt/NewVolume/Personal_Projects/ComfyUI"
  else
    DEFAULT_COMFY="$HOME/ComfyUI"
  fi
  COMFY_DIR="${COMFY_DIR:-$DEFAULT_COMFY}"
  echo "ComfyUI target: $COMFY_DIR"

  if [[ ! -d "$COMFY_DIR" ]]; then
    git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git "$COMFY_DIR"
  fi

  # Symlink USB model weights without modifying them
  mkdir -p "$COMFY_DIR/models/checkpoints" "$COMFY_DIR/models/unet"
  IMG_MODEL="$UI_DIR/models/image/Realistic_Vision_V5.1_fp16-no-ema.safetensors"
  VID_MODEL="$UI_DIR/models/video/Wan2.1-T2V-1.3B-Q4_K_M.gguf"
  [[ -f "$IMG_MODEL" ]] && ln -sf "$IMG_MODEL" "$COMFY_DIR/models/checkpoints/"
  [[ -f "$VID_MODEL" ]] && ln -sf "$VID_MODEL" "$COMFY_DIR/models/unet/"

  # Choose compatible Python (prefer 3.12/3.11 for PyTorch wheels)
  PY_BIN="$(command -v python3.12 || command -v python3.11 || command -v python3)"
  if [[ ! -d "$COMFY_DIR/.venv" ]]; then
    "$PY_BIN" -m venv "$COMFY_DIR/.venv"
  fi
  # shellcheck disable=SC1091
  source "$COMFY_DIR/.venv/bin/activate"
  pip install --upgrade pip
  if command -v nvidia-smi >/dev/null 2>&1; then
    pip install -r "$COMFY_DIR/requirements.txt"
  else
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
    pip install -r "$COMFY_DIR/requirements.txt"
  fi
  COMFY_ARGS=()
  if ! command -v nvidia-smi >/dev/null 2>&1; then
    COMFY_ARGS+=(--cpu)
  fi
  echo "Starting ComfyUI on http://127.0.0.1:8188 ..."
  nohup python "$COMFY_DIR/main.py" --listen 127.0.0.1 --port 8188 "${COMFY_ARGS[@]}" > "$UI_DIR/logs/comfyui.log" 2>&1 &
fi

# Start studio server if not already listening
if python3 -c "import socket; s=socket.socket(); exit(0 if s.connect_ex(('127.0.0.1', int('$PORT')))==0 else 1)" 2>/dev/null; then
  echo "Studio server already running at http://127.0.0.1:$PORT/"
else
  echo "Starting Lorapok AI Studio at http://127.0.0.1:$PORT/ ..."
  cd "$UI_DIR"
  exec python3 server.py "$PORT"
fi
