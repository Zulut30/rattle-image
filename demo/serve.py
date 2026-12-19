"""Local preview on loopback only."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent / "dist")
ThreadingHTTPServer.request_queue_size = 128
with ThreadingHTTPServer(("127.0.0.1", 8787), SimpleHTTPRequestHandler) as server:
    print("Rattle Image preview at http://127.0.0.1:8787", flush=True)
    server.serve_forever()
