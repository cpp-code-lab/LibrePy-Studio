#!/usr/bin/env python3
"""LibrePy Studio server. Standard library only (Python 3.8+).

  python server.py     -> local / Render / bot hosting (uses the PORT env var, default 8000)

Routes
  GET /              serves index.html
  GET /api/health    {"status": "ok"}  (used by the loading dialog)
"""
import json
import os
import time
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

ROOT = Path(__file__).resolve().parent
STARTED = time.time()
HEADERS = [("Cache-Control", "no-store"), ("Access-Control-Allow-Origin", "*")]


def _reply(start_response, status, ctype, body):
    start_response(status, [("Content-Type", ctype), ("Content-Length", str(len(body)))] + HEADERS)
    return [body]


def app(environ, start_response):  # WSGI callable
    path = environ.get("PATH_INFO", "/").split("?", 1)[0]

    if path in ("/api/health", "/health"):
        body = json.dumps({"status": "ok", "uptime": round(time.time() - STARTED, 1)}).encode()
        return _reply(start_response, "200 OK", "application/json", body)

    if path in ("/", "/index.html"):
        page = ROOT / "index.html"
        if page.exists():
            return _reply(start_response, "200 OK", "text/html; charset=utf-8", page.read_bytes())
        return _reply(start_response, "404 Not Found", "text/plain", b"index.html not found next to server.py")

    return _reply(start_response, "404 Not Found", "text/plain", b"Not found")


class _Server(ThreadingMixIn, WSGIServer):
    daemon_threads = True


class _Log(WSGIRequestHandler):
    def log_message(self, fmt, *args):
        print("[%s] %s" % (time.strftime("%H:%M:%S"), fmt % args), flush=True)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    httpd = make_server("0.0.0.0", port, app, server_class=_Server, handler_class=_Log)
    print("LibrePy Studio running on port %d" % port, flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
