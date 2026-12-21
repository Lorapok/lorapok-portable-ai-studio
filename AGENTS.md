# Lorapok Portable AI Studio — Workspace Guide

Portable, zero-dependency local AI studio designed for a 16GB (`exFAT`) `TRANSCEND` USB drive, with optional remote GPU access via Google Colab + Cloudflare Tunnel.

## Directory Layout
> **Note:** The top-level folder is literally spelled `Portable Uncencored` (do not rename or assume `Uncensored`).

```text
LM Models/
└── Portable Uncencored/
    ├── Portable_Uncensored_LLM/          # Untouched LLM package
    │   ├── models/dolphin-2.9-llama3-8b.Q4_K_M.gguf   (4.6G — text-only LLM)
    │   ├── Modelfile                     # Ollama wrapper (temp 0.7, stop <|im_end|>)
    │   ├── run_llm.py                    # llama-cpp-python sample runner (n_ctx=2048)
    │   └── README.txt
    ├── Portable_AI_UI/                   # Lightweight Biological UI studio
    │   ├── index.html                    # Single-file mobile-first PWA UI
    │   ├── server.py                     # Zero-dep Python HTTP bridge & JSONL logger
    │   ├── start.sh / start.bat          # Launchers (127.0.0.1:8765)
    │   ├── manifest.webmanifest          # PWA metadata
    │   ├── ARCHITECTURE_PLAN.md          # Design & roadmap
    │   ├── models/
    │   │   ├── image/Realistic_Vision_V5.1_fp16-no-ema.safetensors  (2.0G, SD 1.5)
    │   │   └── video/Wan2.1-T2V-1.3B-Q4_K_M.gguf                    (938M, Wan 2.1)
    │   ├── outputs/images/
    │   ├── outputs/videos/
    │   └── logs/                         # Per-session JSONL logs
    └── Portable_Uncensored_LLM_Fixed.zip
```

Target USB copy: `/run/media/maizied/TRANSCEND/` (16GB `exFAT`, holds `Portable_Uncensored_LLM` and `Portable_AI_UI` in sync with `MyPassport`).

## Core Constraints & Invariants
- **Do NOT modify or delete model weights** (`.gguf`, `.safetensors`) or `Portable_Uncensored_LLM_Fixed.zip`.
- **Model capability boundary:** `dolphin-2.9-llama3-8b.Q4_K_M.gguf` is **text-only** (Chat / Ask / Steer / Agentic). Image gen requires SD 1.5 via ComfyUI (`:8188`); video gen requires Wan 2.1 on a PC GPU.
- **Zero external dependencies:** Keep `server.py` Python stdlib-only and `index.html` self-contained (no build step, no npm/pip required for the UI server).
- **Portability (`exFAT` / cross-OS):** Preserve compatibility across Windows (`start.bat`), macOS/Linux (`start.sh`), and Android USB-OTG (Termux or PocketPal/ChatterUI). Keep the Android guard that disables `video` mode.
- **No hardcoded secrets/PINs:** Studio PIN is never hardcoded; configure `LP_PIN_SHA256` via environment / `secure-cred-vault`.
- **English-only audio/commands:** Ignore any Bengali (Bangla) speech or background conversation in voice/audio inputs for this project; only act on English commands.

## Architecture & Endpoints (`server.py`)
- Default bind: `http://127.0.0.1:8765/`
- `GET /api/health` — probes Ollama (`:11434/api/tags`), llama.cpp (`:8080/health`), ComfyUI (`:8188/system_stats`), and reports `pin_configured`.
- `GET /api/logs` — lists up to 25 recent `.jsonl`/`.log` files from `./logs/`.
- `GET /api/outputs` — lists generated files in `./outputs/images/` and `./outputs/videos/`.
- `POST /api/verify-pin` — verifies submitted PIN against `LP_PIN_SHA256` env var using constant-time `hmac.compare_digest`.
- `POST /api/chat` — forwards to Ollama (`:11434/api/chat`, default) or llama.cpp (`:8080/v1/chat/completions`), alias `dolphin-local`. Supports both JSON and NDJSON token streaming (`stream: true`).
- `POST /api/agent` — bounded tool-calling helper (`list_dir`, `read_file` auto-safe within workspace; `write_file`, `run_command` require explicit `approved: true`).
- `POST /api/image` — submits SD 1.5 workflow to ComfyUI (`:8188/prompt`), saves `.png` to `outputs/images/`.
- `POST /api/video` — submits Wan 2.1 workflow to ComfyUI (`:8188/prompt`), saves `.mp4` to `outputs/videos/`.
- `POST /api/log` — appends structured events to `./logs/session_YYYY-MM-DD_HH-MM-SS.jsonl`.

## UI Modes (`index.html`)
- 8 modes: `chat`, `ask`, `steer`, `drive`, `keeptrack`, `agent`, `image`, `video`.
- Settings dialog stores `lp_backend_url`, `lp_backend_type` (`ollama` / `llamacpp`), `lp_model_name`, and `lp_comfy_url` in `localStorage`.
- KeepTrack tasks persist in `localStorage` (`lp_keeptrack`) and log changes via `/api/log`.
- Exposes WebMCP tools via `navigator.modelContext.registerTool`: `switch_mode`, `send_prompt`, `check_health`, `list_keeptrack`.

## Sync Rule
After changing files in `Portable_AI_UI/`, sync them to `/run/media/maizied/TRANSCEND/Portable_AI_UI/` (without overwriting `models/` or `logs/`).
