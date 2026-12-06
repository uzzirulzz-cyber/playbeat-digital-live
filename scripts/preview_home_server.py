#!/usr/bin/env python3
"""Local preview server: serves pbwork/ at / and mocks /api/storefront/catalog + /api/auth/me."""
import http.server, json, functools, socketserver

ROOT = "/home/z/my-project/pbwork"
catalog = open("/tmp/catalog.json", "rb").read()

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)
    def do_GET(self):
        if self.path == "/api/storefront/catalog":
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(catalog); return
        if self.path == "/api/auth/me":
            self.send_response(401); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b'{"ok":false}'); return
        super().do_GET()
    def translate_path(self, path):
        if path.startswith("/home-") and path.endswith((".jpg", ".png", ".webp")):
            path = "/dist" + path
        return super().translate_path(path)
    def log_message(self, *a): pass

socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("127.0.0.1", 8901), H) as httpd:
    print("serving on :8901")
    httpd.serve_forever()
