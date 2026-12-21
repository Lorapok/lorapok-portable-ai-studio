# Portable Gemini-Style Multimodal AI Studio — Architectural Plan

## 1. Model Capabilities & Reality Check
- **`dolphin-2.9-llama3-8b.Q4_K_M.gguf` (`4.6 GiB`):** **Text-only** LLM. It powers **Chat Mode** and **Agentic Mode** (reasoning, code, planning, tool-calling). It **cannot** generate images or videos by itself.
- **Image Generation:** Requires a separate diffusion model (e.g., **SD 1.5** `~2 GB` or **SDXL-Turbo** `~6 GB`, or **Flux.1-schnell Q4** `~6–7 GB`) via **ComfyUI** (`:8188`) or **`stable-diffusion.cpp`**.
- **Video Generation:** Requires a separate video model (e.g., **AnimateDiff**, **Stable Video Diffusion**, or **Wan2.1**) via **ComfyUI** + a dedicated GPU (8–24 GB VRAM).
- **16GB (`14.7 GiB`) Transcend Pen Drive Budget:**
  - `Portable_Uncensored_LLM` (`4.6 GiB`) + `SD 1.5 / SDXL-Turbo` (`2–6 GiB`) + `Portable_AI_UI` (`< 5 MB`) = **`~7–11 GiB`** (fits comfortably with room for `outputs/` and `logs/`).
  - Heavy video models can live on **My Passport** (`932 GB`) while the pen drive UI points to them when connected to a GPU machine.

---

## 2. Directory Architecture (Portable, Cross-OS `exFAT`)
```text
TRANSCEND/ (exFAT)
├── Portable_Uncensored_LLM/          # Untouched model package
│   ├── models/dolphin-2.9-llama3-8b.Q4_K_M.gguf
│   ├── Modelfile                     # Ollama wrapper (FROM ./models/...)
│   └── run_llm.py
└── Portable_AI_UI/                   # Lightweight Gemini-style studio
    ├── index.html                    # Mobile-first Gemini UI (Chat/Agent/Image/Video)
    ├── server.py                     # Zero-dependency Python bridge + logger
    ├── start.sh / start.bat          # One-click Linux/macOS/Windows launchers
    ├── ARCHITECTURE_PLAN.md          # This plan
    ├── models/
    │   ├── image/                    # SD 1.5 / SDXL-Turbo weights
    │   └── video/                    # Optional AnimateDiff / SVD weights
    ├── outputs/
    │   ├── images/                   # All generated images saved here
    │   └── videos/                   # All generated videos saved here
    └── logs/                         # Per-session JSONL logs (no OS diagnostics)
```

---

## 3. Four-Mode Execution Pipeline
1. **Chat Mode:**
   - UI sends messages -> `server.py` (`/api/chat`) -> `Ollama` (`:11434`) or `llama.cpp` (`:8080`) using `dolphin-local`.
   - Supports streaming tokens, markdown/code rendering, and conversation history.
2. **Agentic Mode:**
   - `server.py` runs a bounded tool-calling loop with Dolphin (structured JSON tool calls: `read_file`, `write_file`, `list_dir`, `run_command` with user confirmation).
   - Displays collapsible tool-call & result cards in the Gemini UI.
3. **Image Generation Mode:**
   - UI sends prompt/size/steps -> `server.py` (`/api/image`) -> `ComfyUI` (`:8188`) or `sd-cli` -> saves `.png` directly to `outputs/images/` and renders inline preview + download.
4. **Video Generation Mode:**
   - UI sends prompt/frames/fps -> `server.py` (`/api/video`) -> `ComfyUI` (`:8188`) AnimateDiff/SVD workflow -> saves `.mp4` directly to `outputs/videos/` and renders inline `<video>` player.

---

## 4. Cross-Device Compatibility (Windows / macOS / Linux / Android)
- **Drive Format:** `exFAT` (supports files `> 4 GB` on all four OSes).
- **Desktop (Win/Mac/Linux):** Run `start.bat` or `start.sh` -> opens `http://127.0.0.1:8765/`.
- **Android (USB-OTG):** Open the `.gguf` directly in **PocketPal AI** / **ChatterUI**, or run `server.py` inside **Termux** + `llama.cpp`.
