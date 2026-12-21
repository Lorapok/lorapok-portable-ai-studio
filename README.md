# Lorapok Portable AI Studio

A portable, zero-dependency, offline-first local AI studio built by **Lorapok Labs** with the **Biological UI** dark aesthetic. Designed to live on a **16GB (`exFAT`) `TRANSCEND` USB pendrive** and run on Linux, macOS, Windows, and Android USB-OTG—with optional remote GPU acceleration via **Google Colab + Cloudflare Tunnel**.

> **Zero external dependencies:** `server.py` uses Python stdlib only, and `index.html` is a single self-contained PWA file with no build step, npm, or pip required for the UI server.

---

## Live & Hosted Endpoints

| Surface | URL | Notes |
| --- | --- | --- |
| **Local Studio UI** | `http://127.0.0.1:8765/` | Served by `server.py` (never open `index.html` via `file://`) |
| **LAN / Router IP** | `http://<LAN-IP>:8765/` | `server.py` binds to `0.0.0.0:8765` by default (example: `http://192.168.1.124:8765/`) |
| **Hosted Static UI** | `https://lorapok-portable-ai.pages.dev/` | Cloudflare Pages (static `index.html` + `manifest.webmanifest` only — no `models/`, `logs/`, or secrets) |
| **Ollama LLM Backend** | `http://127.0.0.1:11434` | Serves `dolphin-local:latest` (Dolphin 2.9 Llama 3 8B uncensored) |
| **ComfyUI Backend** | `http://127.0.0.1:8188` | Local CPU ComfyUI (`0.49.0`) on `MyPassport`, or remote Colab T4 GPU URL |

---

## Directory Layout

> **Important:** The parent folder on `MyPassport` is literally spelled `Portable Uncencored`. Do not rename it.

### `MyPassport` (Master Copy — `932G`)
```text
/run/media/maizied/MyPassport/LM Models/
├── README.md                                  # This guide
├── AGENTS.md                                  # Workspace rules & invariants
└── Portable Uncencored/
    ├── Portable_Uncensored_LLM/               # Untouched LLM package
    │   ├── models/
    │   │   └── dolphin-2.9-llama3-8b.Q4_K_M.gguf   (4.6G — text-only uncensored LLM)
    │   ├── Modelfile                          # Ollama wrapper (temp 0.7, stop <|im_end|>)
    │   ├── run_llm.py                         # llama-cpp-python sample runner (n_ctx=2048)
    │   └── README.txt
    ├── Portable_AI_UI/                        # Portable Biological UI studio
    │   ├── index.html                         # Single-file animated PWA UI (8 modes + Helpline)
    │   ├── server.py                          # Zero-dep Python HTTP bridge & JSONL logger
    │   ├── start.sh                           # Quick Linux/macOS launcher
    │   ├── start.bat                          # Quick Windows launcher
    │   ├── manifest.webmanifest               # PWA metadata
    │   ├── ARCHITECTURE_PLAN.md               # Design & roadmap
    │   ├── README.md                          # Synced copy of this guide
    │   ├── setup/                             # Cross-device automation kit
    │   │   ├── setup_linux_mac.sh             # Linux/macOS setup (+ optional --with-comfyui)
    │   │   ├── setup_windows.bat              # Windows setup & launcher
    │   │   ├── setup_android_termux.sh        # Android Termux launcher
    │   │   └── colab_comfyui.ipynb            # Google Colab T4 GPU + Cloudflare Tunnel
    │   ├── models/
    │   │   ├── image/Realistic_Vision_V5.1_fp16-no-ema.safetensors   (2.0G, SD 1.5)
    │   │   └── video/Wan2.1-T2V-1.3B-Q4_K_M.gguf                     (938M, Wan 2.1)
    │   ├── outputs/
    │   │   ├── images/                        # Saved .png images from ComfyUI
    │   │   └── videos/                        # Saved .webp/.mp4 videos from ComfyUI
    │   └── logs/                              # Per-session JSONL logs
    ├── ComfyUI/                               # Local CPU ComfyUI v0.49.0 (MyPassport only; keeps / safe)
    │   └── models/                            # Symlinks to Portable_AI_UI/models/ (originals untouched)
    └── Portable_Uncensored_LLM_Fixed.zip      # Original backup archive (do not modify)
```

### `TRANSCEND` 16GB USB Pendrive (`exFAT`)
```text
/run/media/maizied/TRANSCEND/
├── README.md
├── Portable_Uncensored_LLM/                   # Exact byte-for-byte mirror (4.6G)
└── Portable_AI_UI/                            # Exact mirror without ComfyUI venv (2.9G)
```

- **Filesystem:** `exFAT` (supports files `> 4 GB` on Linux, macOS, Windows, and Android).
- **Space budget:** **7.5G used / 7.3G free** (51% of 15G usable).

---

## Model Inventory & Capabilities

| Model File | Size (Exact Bytes) | Role | Host Engine |
| --- | --- | --- | --- |
| `dolphin-2.9-llama3-8b.Q4_K_M.gguf` | `4.6G` (`4,921,258,368`) | **Text-only** uncensored LLM (`Chat`, `Ask`, `Steer`, `Agentic`) | Ollama (`:11434`, alias `dolphin-local`) or `llama.cpp` (`:8080`) |
| `Realistic_Vision_V5.1_fp16-no-ema.safetensors` | `2.0G` (`2,132,625,894`) | Image generation (`Image Gen`) | ComfyUI (`:8188`) |
| `Wan2.1-T2V-1.3B-Q4_K_M.gguf` | `938M` (`982,716,640`) | Video generation (`Video Gen`) | ComfyUI (`:8188`) on GPU + `ComfyUI-GGUF`, `umt5_xxl`, `wan_2.1_vae` |

> **Do NOT modify or delete** any `.gguf`, `.safetensors`, or `Portable_Uncensored_LLM_Fixed.zip` files.

---

## Pendrive Portability Guide (Plug & Play on Any Device)

The pendrive holds the **UI, scripts, and model weights**. Runtime binaries (Python 3, Ollama, `llama.cpp`, ComfyUI) run on the host device.

### 1. Linux / macOS
```bash
cd /path/to/TRANSCEND/Portable_AI_UI
./setup/setup_linux_mac.sh
```
- Checks Python 3, GPU (`nvidia-smi`), and Ollama.
- Automatically registers `dolphin-local` from `../Portable_Uncensored_LLM/Modelfile` if missing.
- Starts `server.py` on `0.0.0.0:8765` and prints both local and LAN URLs.
- Optional: pass `--with-comfyui` to install ComfyUI on a spacious disk (`/mnt/NewVolume/Personal_Projects/ComfyUI` if present, else `~/ComfyUI`) and symlink the USB image/video models without touching the originals.
- Quick launch (skipping setup checks): `./start.sh`

### 2. Windows
1. Plug in the `TRANSCEND` drive.
2. Double-click `Portable_AI_UI\setup\setup_windows.bat` (or `start.bat` for quick launch).
3. Ensure Python 3 and Ollama are installed on the host PC; the script registers `dolphin-local` automatically if missing and opens `http://127.0.0.1:8765/`.

### 3. Android (USB-OTG)
- **Option A — Direct GGUF App (Fastest on phone):** Open `Portable_Uncensored_LLM/models/dolphin-2.9-llama3-8b.Q4_K_M.gguf` directly in **PocketPal AI** or **ChatterUI**.
- **Option B — Studio UI in Termux:**
  ```bash
  bash /path/to/TRANSCEND/Portable_AI_UI/setup/setup_android_termux.sh
  ```
  Installs Python if missing and runs `server.py` on `http://127.0.0.1:8765/`. Video Gen is **automatically disabled on Android** to prevent crashes.
- **Option C — Phone browser over Wi-Fi or Tunnel:** Open `http://<LAN-IP>:8765/` on the same router (allow port `8765` in `ufw` if needed), or open `https://lorapok-portable-ai.pages.dev/` with a live `https://*.trycloudflare.com` tunnel URL pasted into **Settings → Remote Tunnel URL**.

### 4. Google Colab T4 GPU (Fast Image & Video Gen)
1. Upload `Portable_AI_UI/setup/colab_comfyui.ipynb` to Google Colab.
2. Set `Runtime → Change runtime type → T4 GPU`.
3. Run all 3 cells—Cell 3 prints a `https://*.trycloudflare.com` URL.
4. Paste it into **Lorapok AI Studio → Settings → ComfyUI URL** (renders SD 1.5 images in seconds instead of minutes on CPU).

---

## Remote Access & Cloudflare Tunnel

Ollama rejects cross-origin browser requests (`HTTP 403`) from `https://lorapok-portable-ai.pages.dev/`. Always tunnel **`server.py` (`:8765`)**, not Ollama directly—`server.py` sets `Access-Control-Allow-Origin: *` and exposes `/api/tags` as a CORS-safe proxy:

```bash
cloudflared tunnel --url http://127.0.0.1:8765 --no-autoupdate
```

Paste the printed `https://*.trycloudflare.com` URL into **Settings → Remote Tunnel URL** on `https://lorapok-portable-ai.pages.dev/`.

> **Security note:** Account-less `trycloudflare.com` quick tunnels are temporary and unauthenticated. Close the tunnel when finished or share the URL privately only.

### Re-deploying Static UI to Cloudflare Pages
Only deploy `index.html` and `manifest.webmanifest` from a clean staging folder—never upload `models/`, `logs/`, `outputs/`, or `server.py`:

```bash
mkdir -p /tmp/cf-stage
cp Portable_AI_UI/index.html Portable_AI_UI/manifest.webmanifest /tmp/cf-stage/
wrangler pages deploy /tmp/cf-stage --project-name=lorapok-portable-ai --branch=main
```

---

## UI Features & All 8 Modes

- **Design:** Animated dark **Biological UI** (GPU-composited aurora backdrop, layered glassmorphism, inline SVG icons, WCAG AA contrast, `40–44px` touch targets, `prefers-reduced-motion` support, mobile drawer below `1100px`).
- **History Sidebar:** **New Chat**, live search, thread switching, delete, **Export MD**, **Export JSON** (persisted in `localStorage`).
- **Message Controls:** Safe Markdown rendering, fenced code blocks with one-click **Copy**, per-message **Copy / Edit / Retry**, **Stop generating** (`AbortController` / `Esc`), blinking streaming cursor, typing dots, and error cards with **Open Helpline**.
- **Built-in 5-Tab Helpline & Guidelines Drawer:** *Quick Start*, *All 8 Modes*, *Prompting & Keys*, *Uncensored & Privacy*, *Troubleshooting*.
- **Pop-out Chat Head:** Draggable floating chat bubble to minimize/restore the studio.
- **WebMCP Hooks:** Registers `switch_mode`, `send_prompt`, `check_health`, and `list_keeptrack` when `navigator.modelContext` is enabled in the browser.

| Mode | Purpose |
| --- | --- |
| **Chat** | Full multi-turn conversation with `dolphin-local` (NDJSON token streaming) |
| **Ask** | Fast, direct, low-fluff answers |
| **Steer** | Opens custom system directive bar to shape tone/format/persona |
| **Drive** | Shows models, saved output counts, recent logs; saves quick notes to `./logs/` |
| **KeepTrack** | Persistent checklist in `localStorage` (`lp_keeptrack`), logged on change |
| **Agentic** | Bounded workspace tools (`list_dir`/`read_file` auto-safe, `models/` blocked; `write_file`/`run_command` require **Approve & Run**) |
| **Image Gen** | Sends SD 1.5 workflow to ComfyUI (`:8188`), saves `.png` to `outputs/images/`, renders inline preview & download |
| **Video Gen** | Sends Wan 2.1 workflow to ComfyUI (`:8188`), saves to `outputs/videos/` (disabled on Android) |

### Keyboard Shortcuts
- `Enter` — Send message
- `Shift + Enter` — New line
- `Esc` — Stop generating or close open dialog

---

## `server.py` API Reference

Default bind: `0.0.0.0:8765` (override port/host via `python3 server.py <port> <host>` or `LP_HOST`).

| Method & Path | Description |
| --- | --- |
| `GET /api/health` | Probes Ollama (`:11434`), llama.cpp (`:8080`), ComfyUI (`:8188`); returns `streaming` and `pin_configured` |
| `GET /api/tags` | CORS-safe proxy to Ollama `/api/tags` |
| `GET /api/logs` | Lists up to 25 recent `.jsonl` / `.log` files in `./logs/` |
| `GET /api/outputs` | Lists saved files in `./outputs/images/` and `./outputs/videos/` |
| `POST /api/chat` | Bridges Ollama (`/api/chat`) or `llama.cpp` (`/v1/chat/completions`); supports `stream: true` (NDJSON) and `stream: false` (returns both `reply` and `message.content`) |
| `POST /api/agent` | Bounded tool runner (`list_dir`, `read_file`, `write_file`, `run_command`); blocks `models/`, gates writes/commands with `approved: true` |
| `POST /api/image` | Submits SD 1.5 workflow to ComfyUI (`:8188`), polls `/history`, saves `.png` to `outputs/images/` |
| `POST /api/video` | Submits Wan 2.1 workflow to ComfyUI (`:8188`), polls `/history`, saves to `outputs/videos/` |
| `POST /api/verify-pin` | Constant-time SHA-256 check against `LP_PIN_SHA256` env var (returns `503` if unset) |
| `POST /api/log` | Appends timestamped JSONL event to `./logs/session_YYYY-MM-DD_HH-MM-SS.jsonl` |

---

## Uncensored Chat & Optional PIN Lock

- **`dolphin-local:latest`** runs locally with **no cloud moderation filter**.
- **Open by default:** `LP_PIN_SHA256` is unset (`pin_configured: false`), so **no PIN is required**.
- **Optional lock:** Never hardcode a PIN in source files. To enable locking later, export a SHA-256 hash before starting `server.py`:
  ```bash
  export LP_PIN_SHA256="$(printf '%s' 'YOUR_PIN' | sha256sum | awk '{print $1}')"
  python3 server.py 8765
  ```

---

## Local ComfyUI Verification (CPU on `MyPassport`)

- Installed at `/run/media/maizied/MyPassport/LM Models/Portable Uncencored/ComfyUI` (`v0.49.0`, PyTorch `2.16.0+cpu`, Python `3.14.4`) so the host root disk `/` stays untouched.
- Start manually anytime:
  ```bash
  "/run/media/maizied/MyPassport/LM Models/Portable Uncencored/ComfyUI/.venv/bin/python" \
    "/run/media/maizied/MyPassport/LM Models/Portable Uncencored/ComfyUI/main.py" \
    --listen 127.0.0.1 --port 8188 --cpu
  ```
- **Verified SD 1.5 output:** `outputs/images/image_20261221_114431_42.png` (`83K`, `256×256` RGB PNG, 6 steps, seed `42`, `1m19s` on CPU). Expect `~2–5 min` for `512×512` on CPU; use Colab T4 GPU for fast rendering and Wan 2.1 video.

---

## Syncing `MyPassport` ↔ `TRANSCEND` Pendrive

After editing any file in `Portable_AI_UI/`, sync to the pendrive **without overwriting `models/` or `logs/`**:

```bash
SRC="/run/media/maizied/MyPassport/LM Models/Portable Uncencored/Portable_AI_UI"
DST="/run/media/maizied/TRANSCEND/Portable_AI_UI"
cp "$SRC/index.html" "$SRC/server.py" "$SRC/start.sh" "$SRC/start.bat" \
   "$SRC/manifest.webmanifest" "$SRC/ARCHITECTURE_PLAN.md" "$SRC/README.md" "$DST/"
mkdir -p "$DST/setup" && cp "$SRC/setup/"* "$DST/setup/"
sync
```

---

## Troubleshooting

- **`Failed to fetch`:** Confirm `server.py` is running on `:8765` and open `http://127.0.0.1:8765/` (not `file://`). Clear any stale URL in **Settings → Remote Tunnel URL**.
- **LAN / Router IP won't load on phone:** Allow port `8765` through Ubuntu firewall:
  ```bash
  sudo ufw allow 8765/tcp
  ```
  Also verify both devices share the same Wi-Fi and router AP/Client Isolation is disabled. Or use the HTTPS `trycloudflare.com` tunnel URL instead.
- **`Ollama Offline` / `403` from hosted site:** Run `ollama serve`, verify `ollama list` shows `dolphin-local`, and tunnel `server.py` (`:8765`) rather than Ollama (`:11434`).
- **`ComfyUI offline`:** Start local ComfyUI (`:8188`) or paste a Colab `trycloudflare.com` URL into **Settings → ComfyUI URL**.
- **Slow CPU responses:** Switch to **Ask** mode for shorter replies, use **Stop** (`Esc`) to cancel, or use a Colab GPU tunnel.
- **Video Gen disabled on Android:** Intentional guard to prevent mobile browser crashes.
