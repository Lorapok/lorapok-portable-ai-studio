# Security Policy

## Local-First Privacy
- All chat, image, and video processing stays local by default (or routes only to an endpoint you explicitly configure in Settings).
- Session logs stay under `./logs/` and conversation threads stay in browser `localStorage`.

## PIN Locking
- Never hardcode PINs or secrets in source files.
- To enable optional PIN locking on `server.py`, set `LP_PIN_SHA256` to the SHA-256 hex digest of your chosen PIN. Verification uses constant-time `hmac.compare_digest`.

## Remote Tunnels
- Account-less `trycloudflare.com` quick tunnels are temporary and unauthenticated. Close tunnels when not in use.

## Reporting a Vulnerability
Please report security issues privately through GitHub Security Advisories or contact the Lorapok Labs maintainers directly rather than opening a public issue.
