# Contributing to Lorapok Portable AI Studio

Thank you for contributing! Please follow these guidelines to keep the studio fast, portable, and safe:

1. **Zero external runtime dependencies:** Keep `server.py` Python stdlib-only and `index.html` self-contained (no build step required to run from a USB drive).
2. **Cross-OS `exFAT` portability:** Changes must remain compatible with Linux, macOS, Windows (`start.bat`), and Android USB-OTG (Termux). Keep the Android guard that disables `video` mode.
3. **Never commit weights, logs, or secrets:** Do not commit `.gguf`, `.safetensors`, `.zip`, `.jsonl`, `models/`, `outputs/`, `logs/`, or hardcoded PINs/tokens.
4. **Pull requests:** Open focused PRs against `main` and ensure the unified CI workflow passes.
