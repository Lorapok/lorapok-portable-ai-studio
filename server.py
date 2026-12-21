#!/usr/bin/env python3
"""
Portable Gemini-Style Local AI UI Server (Zero external dependencies).
Bridges Chat / Ask / Steer / Agentic / Image / Video UI to local Ollama,
llama.cpp, or ComfyUI, supports NDJSON token streaming, vault-hash PIN
verification, bounded workspace tools, and clean JSONL session logging
without ever touching model weights.
"""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from urllib.parse import urlencode
import datetime
import hashlib
import hmac
import json
import os
import random
import subprocess
import sys
import threading
import time
import webbrowser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.abspath(os.path.join(BASE_DIR, "models"))
LOG_DIR = os.path.join(BASE_DIR, "logs")
OUT_DIR = os.path.join(BASE_DIR, "outputs")
IMG_DIR = os.path.join(OUT_DIR, "images")
VID_DIR = os.path.join(OUT_DIR, "videos")
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(VID_DIR, exist_ok=True)

SESSION_LOG = os.path.join(
    LOG_DIR, f"session_{datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.jsonl"
)


def append_log(entry: dict) -> None:
    entry["ts"] = datetime.datetime.now().isoformat(timespec="seconds")
    with open(SESSION_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def _safe_path(rel_path: str) -> str:
    """Resolve a path strictly inside BASE_DIR and block writes/reads into models/."""
    cleaned = (rel_path or ".").lstrip("/\\")
    target = os.path.abspath(os.path.join(BASE_DIR, cleaned))
    if os.path.commonpath([BASE_DIR, target]) != BASE_DIR:
        raise ValueError("Path escapes Portable_AI_UI workspace")
    return target


def _is_under_models(abs_path: str) -> bool:
    try:
        return os.path.commonpath([MODELS_DIR, os.path.abspath(abs_path)]) == MODELS_DIR
    except ValueError:
        return False


def _build_sd15_workflow(prompt: str, negative: str, width: int, height: int, steps: int, seed: int) -> dict:
    return {
        "3": {
            "class_type": "KSampler",
            "inputs": {
                "seed": seed,
                "steps": steps,
                "cfg": 7.0,
                "sampler_name": "euler",
                "scheduler": "normal",
                "denoise": 1.0,
                "model": ["4", 0],
                "positive": ["6", 0],
                "negative": ["7", 0],
                "latent_image": ["5", 0],
            },
        },
        "4": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {"ckpt_name": "Realistic_Vision_V5.1_fp16-no-ema.safetensors"},
        },
        "5": {
            "class_type": "EmptyLatentImage",
            "inputs": {"width": width, "height": height, "batch_size": 1},
        },
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["4", 1]}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"text": negative, "clip": ["4", 1]}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["4", 2]}},
        "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": "lorapok_img", "images": ["8", 0]}},
    }


def _build_wan_workflow(prompt: str, width: int, height: int, length: int, steps: int, seed: int) -> dict:
    return {
        "1": {
            "class_type": "UnetLoaderGGUF",
            "inputs": {"unet_name": "Wan2.1-T2V-1.3B-Q4_K_M.gguf"},
        },
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors", "type": "wan"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "wan_2.1_vae.safetensors"}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry, low quality, distorted", "clip": ["2", 0]}},
        "6": {
            "class_type": "EmptyHunyuanLatentVideo",
            "inputs": {"width": width, "height": height, "length": length, "batch_size": 1},
        },
        "7": {
            "class_type": "KSampler",
            "inputs": {
                "seed": seed,
                "steps": steps,
                "cfg": 6.0,
                "sampler_name": "uni_pc",
                "scheduler": "simple",
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": ["4", 0],
                "negative": ["5", 0],
                "latent_image": ["6", 0],
            },
        },
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}},
        "9": {
            "class_type": "SaveAnimatedWEBP",
            "inputs": {"filename_prefix": "lorapok_vid", "fps": 12, "lossless": False, "quality": 85, "method": "default", "images": ["8", 0]},
        },
    }


class PortableAIHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def log_message(self, format, *args):
        pass

    def _send_json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _start_ndjson(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()

    def _write_ndjson(self, payload: dict) -> None:
        line = (json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8")
        self.wfile.write(line)
        self.wfile.flush()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path == "/api/health":
            ollama_ok = self._probe("http://127.0.0.1:11434/api/tags")
            llamacpp_ok = self._probe("http://127.0.0.1:8080/health")
            comfy_ok = self._probe("http://127.0.0.1:8188/system_stats")
            pin_configured = bool(os.environ.get("LP_PIN_SHA256", "").strip())
            self._send_json(
                200,
                {
                    "ok": True,
                    "streaming": True,
                    "pin_configured": pin_configured,
                    "backends": {
                        "ollama": ollama_ok,
                        "llamacpp": llamacpp_ok,
                        "comfyui": comfy_ok,
                    },
                    "log_file": os.path.basename(SESSION_LOG),
                },
            )
            return

        if self.path == "/api/tags":
            try:
                with urlopen(Request("http://127.0.0.1:11434/api/tags", method="GET"), timeout=5) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                self._send_json(200, payload)
            except Exception as e:
                self._send_json(502, {"models": [], "error": f"Ollama unreachable: {e}"})
            return

        if self.path == "/api/logs":
            files = sorted(
                [f for f in os.listdir(LOG_DIR) if f.endswith(".jsonl") or f.endswith(".log")],
                reverse=True,
            )[:25]
            self._send_json(200, {"logs": files, "current": os.path.basename(SESSION_LOG)})
            return

        if self.path == "/api/outputs":
            images = sorted(
                [f for f in os.listdir(IMG_DIR) if not f.startswith(".")], reverse=True
            )[:20]
            videos = sorted(
                [f for f in os.listdir(VID_DIR) if not f.startswith(".")], reverse=True
            )[:20]
            self._send_json(
                200,
                {
                    "images": [f"outputs/images/{f}" for f in images],
                    "videos": [f"outputs/videos/{f}" for f in videos],
                },
            )
            return

        super().do_GET()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            self._send_json(400, {"error": "Invalid JSON"})
            return

        if self.path == "/api/chat":
            self._handle_chat(data)
            return
        if self.path == "/api/verify-pin":
            self._handle_verify_pin(data)
            return
        if self.path == "/api/agent":
            self._handle_agent_tool(data)
            return
        if self.path == "/api/image":
            self._handle_media(data, "image")
            return
        if self.path == "/api/video":
            self._handle_media(data, "video")
            return
        if self.path == "/api/log":
            append_log(data)
            self._send_json(200, {"saved": True})
            return

        self._send_json(404, {"error": "Not found"})

    def _probe(self, url: str) -> bool:
        try:
            with urlopen(Request(url, method="GET"), timeout=0.6) as resp:
                return resp.status < 500
        except Exception:
            return False

    def _handle_verify_pin(self, data: dict) -> None:
        expected_hash = os.environ.get("LP_PIN_SHA256", "").strip().lower()
        pin = str(data.get("pin", "")).strip()
        if not expected_hash:
            self._send_json(
                503,
                {
                    "ok": False,
                    "configured": False,
                    "error": "LP_PIN_SHA256 is not set in environment (load from secure-cred-vault).",
                },
            )
            return
        if not pin:
            self._send_json(400, {"ok": False, "configured": True, "error": "PIN required."})
            return
        candidate_hash = hashlib.sha256(pin.encode("utf-8")).hexdigest().lower()
        matched = hmac.compare_digest(candidate_hash, expected_hash)
        append_log({"event": "pin_verify", "ok": matched})
        self._send_json(200 if matched else 403, {"ok": matched, "configured": True})

    def _handle_chat(self, data: dict) -> None:
        backend = data.get("backend", "ollama")
        model = data.get("model", "dolphin-local")
        messages = data.get("messages", [])
        mode = data.get("mode", "chat")
        endpoint = data.get("endpoint", "").strip()
        stream = bool(data.get("stream", False))

        append_log({"event": "request", "mode": mode, "backend": backend, "model": model, "stream": stream, "messages": messages[-1:]})

        if stream:
            self._handle_chat_stream(backend, model, messages, mode, endpoint)
            return

        try:
            if backend == "llamacpp":
                url = endpoint or "http://127.0.0.1:8080/v1/chat/completions"
                payload = {"model": model, "messages": messages, "stream": False}
                req = Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urlopen(req, timeout=180) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                reply = res["choices"][0]["message"]["content"]
            else:
                url = endpoint or "http://127.0.0.1:11434/api/chat"
                payload = {"model": model, "messages": messages, "stream": False}
                req = Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urlopen(req, timeout=180) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                reply = res.get("message", {}).get("content", "")

            append_log({"event": "response", "mode": mode, "reply_preview": reply[:300]})
            self._send_json(200, {"reply": reply, "message": {"role": "assistant", "content": reply}})
        except (URLError, HTTPError, KeyError, TimeoutError, OSError) as e:
            err = f"Local backend unreachable ({backend}): {e}"
            append_log({"event": "error", "error": err})
            self._send_json(502, {"error": err})

    def _handle_chat_stream(self, backend: str, model: str, messages: list, mode: str, endpoint: str) -> None:
        self._start_ndjson()
        full_parts = []
        try:
            if backend == "llamacpp":
                url = endpoint or "http://127.0.0.1:8080/v1/chat/completions"
                payload = {"model": model, "messages": messages, "stream": True}
                req = Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urlopen(req, timeout=180) as resp:
                    for raw_line in resp:
                        line = raw_line.decode("utf-8", errors="ignore").strip()
                        if not line.startswith("data:"):
                            continue
                        chunk = line[5:].strip()
                        if chunk == "[DONE]":
                            break
                        obj = json.loads(chunk)
                        delta = obj.get("choices", [{}])[0].get("delta", {}).get("content", "")
                        if delta:
                            full_parts.append(delta)
                            self._write_ndjson({"token": delta})
            else:
                url = endpoint or "http://127.0.0.1:11434/api/chat"
                payload = {"model": model, "messages": messages, "stream": True}
                req = Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urlopen(req, timeout=180) as resp:
                    for raw_line in resp:
                        line = raw_line.decode("utf-8", errors="ignore").strip()
                        if not line:
                            continue
                        obj = json.loads(line)
                        delta = obj.get("message", {}).get("content", "")
                        if delta:
                            full_parts.append(delta)
                            self._write_ndjson({"token": delta})
                        if obj.get("done"):
                            break

            reply = "".join(full_parts)
            append_log({"event": "response", "mode": mode, "stream": True, "reply_preview": reply[:300]})
            self._write_ndjson({"done": True, "reply": reply})
        except (URLError, HTTPError, KeyError, TimeoutError, OSError, BrokenPipeError, json.JSONDecodeError) as e:
            err = f"Stream error ({backend}): {e}"
            append_log({"event": "error", "error": err})
            try:
                self._write_ndjson({"error": err, "done": True})
            except Exception:
                pass

    def _handle_agent_tool(self, data: dict) -> None:
        tool = str(data.get("tool", "")).strip()
        args = data.get("args") or {}
        approved = bool(data.get("approved", False))

        if tool not in {"list_dir", "read_file", "write_file", "run_command"}:
            self._send_json(400, {"error": f"Unknown tool: {tool}"})
            return

        if tool in {"write_file", "run_command"} and not approved:
            self._send_json(
                403,
                {
                    "ok": False,
                    "requires_approval": True,
                    "tool": tool,
                    "args": args,
                    "message": f"Explicit approval required before executing '{tool}'.",
                },
            )
            return

        try:
            if tool == "list_dir":
                target = _safe_path(args.get("path", "."))
                if not os.path.isdir(target):
                    self._send_json(404, {"ok": False, "error": "Directory not found"})
                    return
                entries = sorted(os.listdir(target))[:100]
                result = {"entries": entries}
            elif tool == "read_file":
                target = _safe_path(args.get("path", ""))
                if _is_under_models(target):
                    self._send_json(403, {"ok": False, "error": "Reading binary model weights is blocked."})
                    return
                if not os.path.isfile(target):
                    self._send_json(404, {"ok": False, "error": "File not found"})
                    return
                with open(target, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read(16384)
                result = {"path": os.path.relpath(target, BASE_DIR), "content": content}
            elif tool == "write_file":
                target = _safe_path(args.get("path", ""))
                if _is_under_models(target):
                    self._send_json(403, {"ok": False, "error": "Modifying models/ is forbidden."})
                    return
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with open(target, "w", encoding="utf-8") as f:
                    f.write(str(args.get("content", "")))
                result = {"path": os.path.relpath(target, BASE_DIR), "written": True}
            else:  # run_command (approved)
                cmd = str(args.get("command", "")).strip()
                if not cmd:
                    self._send_json(400, {"ok": False, "error": "Empty command"})
                    return
                proc = subprocess.run(
                    cmd,
                    shell=True,
                    cwd=BASE_DIR,
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                result = {
                    "returncode": proc.returncode,
                    "stdout": proc.stdout[:8192],
                    "stderr": proc.stderr[:4096],
                }

            append_log({"event": "agent_tool", "tool": tool, "approved": approved})
            self._send_json(200, {"ok": True, "tool": tool, "result": result})
        except (ValueError, OSError, subprocess.TimeoutExpired) as e:
            append_log({"event": "agent_tool_error", "tool": tool, "error": str(e)})
            self._send_json(400, {"ok": False, "error": str(e)})

    def _handle_media(self, data: dict, kind: str) -> None:
        prompt = str(data.get("prompt", "")).strip()
        if not prompt:
            self._send_json(400, {"ok": False, "error": "Prompt is required."})
            return

        comfy_base = (str(data.get("endpoint", "")).strip() or "http://127.0.0.1:8188").rstrip("/")
        target_dir = IMG_DIR if kind == "image" else VID_DIR
        rel_dir = f"outputs/{'images' if kind == 'image' else 'videos'}"
        seed = int(data.get("seed") or random.randint(1, 2**31 - 1))

        append_log({"event": f"{kind}_prompt", "prompt": prompt[:300], "endpoint": comfy_base, "output_dir": rel_dir})

        if not self._probe(f"{comfy_base}/system_stats"):
            err = (
                f"ComfyUI ({comfy_base}) is offline. Start ComfyUI locally or paste your Colab "
                f"ComfyUI URL in Settings to render {kind}s to {rel_dir}/."
            )
            self._send_json(502, {"ok": False, "error": err, "output_dir": rel_dir})
            return

        try:
            if kind == "image":
                workflow = _build_sd15_workflow(
                    prompt=prompt,
                    negative=str(data.get("negative", "blurry, watermark, low quality")),
                    width=int(data.get("width", 512)),
                    height=int(data.get("height", 512)),
                    steps=int(data.get("steps", 20)),
                    seed=seed,
                )
                timeout_s = 120
            else:
                workflow = _build_wan_workflow(
                    prompt=prompt,
                    width=int(data.get("width", 512)),
                    height=int(data.get("height", 320)),
                    length=int(data.get("frames", 25)),
                    steps=int(data.get("steps", 20)),
                    seed=seed,
                )
                timeout_s = 300

            req = Request(
                f"{comfy_base}/prompt",
                data=json.dumps({"prompt": workflow}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(req, timeout=30) as resp:
                queued = json.loads(resp.read().decode("utf-8"))
            prompt_id = queued.get("prompt_id")
            if not prompt_id:
                raise ValueError(f"Unexpected ComfyUI response: {queued}")

            deadline = time.time() + timeout_s
            output_info = None
            while time.time() < deadline:
                time.sleep(1.5)
                with urlopen(Request(f"{comfy_base}/history/{prompt_id}", method="GET"), timeout=15) as hr:
                    hist = json.loads(hr.read().decode("utf-8"))
                entry = hist.get(prompt_id)
                if entry and entry.get("outputs"):
                    for node_out in entry["outputs"].values():
                        items = node_out.get("images") or node_out.get("gifs") or node_out.get("videos")
                        if items:
                            output_info = items[0]
                            break
                if output_info:
                    break

            if not output_info:
                self._send_json(504, {"ok": False, "error": f"Timed out waiting for ComfyUI job {prompt_id}."})
                return

            qs = urlencode({
                "filename": output_info["filename"],
                "subfolder": output_info.get("subfolder", ""),
                "type": output_info.get("type", "output"),
            })
            with urlopen(Request(f"{comfy_base}/view?{qs}", method="GET"), timeout=60) as vr:
                blob = vr.read()

            ext = os.path.splitext(output_info["filename"])[1] or (".png" if kind == "image" else ".webp")
            out_name = f"{kind}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{seed}{ext}"
            out_path = os.path.join(target_dir, out_name)
            with open(out_path, "wb") as f:
                f.write(blob)

            rel_url = f"{rel_dir}/{out_name}"
            append_log({"event": f"{kind}_saved", "file": rel_url, "prompt_id": prompt_id})
            self._send_json(200, {"ok": True, "url": rel_url, "file": out_name, "seed": seed})
        except (URLError, HTTPError, ValueError, KeyError, TimeoutError, OSError) as e:
            err = f"ComfyUI {kind} generation failed: {e}"
            append_log({"event": "error", "error": err})
            self._send_json(502, {"ok": False, "error": err})


def _get_lan_ip() -> str:
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("1.1.1.1", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    host = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("LP_HOST", "0.0.0.0")
    server = ThreadingHTTPServer((host, port), PortableAIHandler)
    local_url = f"http://127.0.0.1:{port}/"
    lan_url = f"http://{_get_lan_ip()}:{port}/"
    print(f"Portable Gemini-Style AI UI running at {local_url}")
    if host == "0.0.0.0":
        print(f"LAN / Router IP access: {lan_url}")
    print(f"Logs saved to: {SESSION_LOG}")
    threading.Timer(0.6, lambda: webbrowser.open(local_url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()


if __name__ == "__main__":
    main()
