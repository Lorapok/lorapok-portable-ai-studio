# Privacy Policy

## Local-First by Design
**Lorapok Portable AI Studio** runs locally on your device or USB drive (`TRANSCEND`). We do **not** operate any cloud telemetry, analytics, ads, or user tracking servers.

## What Data Is Stored Locally
- **Conversation history:** Stored strictly in your browser's `localStorage` (`lp_threads`, `lp_keeptrack`, preferences, custom names/avatars).
- **Session logs:** Written strictly to `./logs/session_*.jsonl` on your local disk or USB drive.
- **Generated media:** Saved strictly to `./outputs/images/` and `./outputs/videos/`.

## Remote Tunnels & Hosted UI
- The static UI hosted at `https://lorapok-portable-ai.pages.dev/` only serves `index.html` and `manifest.webmanifest`.
- If you connect a remote tunnel URL (for example Google Colab or `trycloudflare.com`), prompts are sent directly from your browser to the endpoint you configured.

## Contact
Questions about privacy: **Lorapok Labs** (`mdshuvo40@gmail.com`).
