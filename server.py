#!/usr/bin/env python3
"""LibrePy Studio server. Standard library only (Python 3.8+).

Works two ways with the same file:
  * Local / bot hosting:  python server.py   (uses PORT env var, default 8000)
  * Vercel (WSGI):        exposes `app`, serves index.html and /api/health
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


def app(environ, start_response):
    path = environ.get("PATH_INFO", "/").split("?", 1)[0]

    if path in ("/api/health", "/health"):
        body = json.dumps({"status": "ok", "uptime": round(time.time() - STARTED, 1)}).encode()
        start_response("200 OK", [("Content-Type", "application/json"),
                                  ("Content-Length", str(len(body)))] + HEADERS)
        return [body]

    if path in ("/", "/index.html"):
        page = ROOT / "index.html"
        if page.exists():
            body = page.read_bytes()
            start_response("200 OK", [("Content-Type", "text/html; charset=utf-8"),
                                      ("Content-Length", str(len(body)))] + HEADERS)
            return [body]
        body = b"index.html not found next to server.py"
    else:
        body = b"Not found"
    start_response("404 Not Found", [("Content-Type", "text/plain"),
                                     ("Content-Length", str(len(body)))] + HEADERS)
    return [body]


class _Server(ThreadingMixIn, WSGIServer):
    daemon_threads = True


class _Quiet(WSGIRequestHandler):
    def log_message(self, fmt, *args):
        print("[%s] %s" % (time.strftime("%H:%M:%S"), fmt % args), flush=True)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    httpd = make_server("0.0.0.0", port, app, server_class=_Server, handler_class=_Quiet)
    print(f"LibrePy Studio running on port {port}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
