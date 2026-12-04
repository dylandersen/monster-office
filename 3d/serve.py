"""Serve the Studio on loopback, with Apple Foundation Models when available."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import BoundedSemaphore, Timer
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
CHAT = "/3d/chat"
STUDIO = {"/3d", "/3d/", "/3d/index.html"}
LIMIT = 32_768


def compile_model(temp):
    compiler = shutil.which("swiftc")
    if sys.platform != "darwin" or not compiler:
        return None
    executable = Path(temp, "chat-model")
    try:
        subprocess.run([
            compiler, "-O", "-module-cache-path", str(Path(temp, "swift-cache")),
            str(ROOT / "3d/chat-model.swift"), "-o", str(executable),
        ], check=True, capture_output=True, timeout=45)
        subprocess.run([executable, "--ready"], check=True, capture_output=True, timeout=8)
        return executable
    except (subprocess.SubprocessError, OSError):
        return None


def valid_turn(turn):
    if not isinstance(turn, dict):
        return False
    profile, history, prompt = (turn.get(key) for key in ("character", "history", "prompt"))
    return (
        isinstance(profile, dict)
        and all(isinstance(profile.get(key), str) and len(profile[key]) <= 200
                for key in ("name", "family", "description"))
        and isinstance(prompt, str) and 0 < len(prompt.strip()) <= 500
        and isinstance(history, list) and len(history) <= 8
        and all(isinstance(item, dict) and item.get("role") in {"user", "assistant"}
                and isinstance(item.get("text"), str) and len(item["text"]) <= 900 for item in history)
    )


class StudioHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path not in STUDIO or not self.server.model:
            return super().do_GET()
        html = (ROOT / "3d/index.html").read_text(encoding="utf-8").replace(
            "<!-- chat-transport -->", f'<meta name="monster-chat-endpoint" content="{CHAT}">',
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(html)

    def do_POST(self):
        if self.path != CHAT or not self.server.model:
            self.send_error(404)
            return

        host = self.headers.get("Host")
        allowed_hosts = {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}
        if host not in allowed_hosts or self.headers.get("Origin") != f"http://{host}":
            self.send_error(403)
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if not 1 <= length <= LIMIT:
                raise ValueError("Invalid request length")
            if self.headers.get_content_type() != "application/json":
                raise ValueError("Expected JSON")
            self.connection.settimeout(5)
            body = self.rfile.read(length)
            if not valid_turn(json.loads(body)):
                raise ValueError("Invalid chat turn")
        except (ValueError, TimeoutError):
            self.send_error(400)
            return

        if not self.server.capacity.acquire(blocking=False):
            self.send_error(503, "The local model is busy. Try again in a moment.")
            return

        try:
            self.stream_turn(body)
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            return
        finally:
            self.server.capacity.release()

    def stream_turn(self, body):
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        with subprocess.Popen([self.server.model], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL) as worker:
            timeout = Timer(35, worker.kill)
            timeout.start()
            try:
                worker.stdin.write(body)
                worker.stdin.close()
                for line in worker.stdout:
                    self.wfile.write(line)
                    self.wfile.flush()
                if worker.wait() != 0:
                    self.wfile.write(b'{"type":"error","text":"The on-device reply was interrupted."}\n')
            finally:
                timeout.cancel()
                if worker.poll() is None:
                    worker.kill()


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--port", type=int, default=4173)
    options.add_argument("--guide-only", action="store_true")
    args = options.parse_args()
    with tempfile.TemporaryDirectory(prefix="monster-office-chat-") as temp:
        model = None if args.guide_only else compile_model(temp)
        handler = partial(StudioHandler, directory=ROOT)
        with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
            server.model = model
            server.capacity = BoundedSemaphore(2)
            print(f"Monster Office • http://127.0.0.1:{args.port}/3d/#chat-demo", flush=True)
            print("Chat: Apple on-device model" if model else "Chat: built-in Studio guide", flush=True)
            server.serve_forever()


if __name__ == "__main__":
    main()
