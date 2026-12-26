#!/usr/bin/env python3
"""The features probe's page over https, isolated under /iso/ and /coop/; POST /row appends a row to ROWS, POST
/beacon/<token> keeps the body's length, GET /seen/<token> gives it back to any origin. serve.py DIR CERT KEY PORT ROWS
(CERT - serves plain http)"""
import http.server
import json
import ssl
import sys
from functools import partial

ISOLATION = {"Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Embedder-Policy": "require-corp",
             "Cross-Origin-Resource-Policy": "same-origin"}
BEACONS = {}


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".js": "text/javascript", ".mjs": "text/javascript", ".wasm": "application/wasm"}

    def translate_path(self, path):
        return super().translate_path(path.removeprefix("/iso").removeprefix("/coop"))

    def end_headers(self):
        if self.path.startswith(("/iso/", "/coop/")):
            for k, v in ISOLATION.items():
                self.send_header(k, v)
        else:
            self.send_header("Cross-Origin-Resource-Policy", "cross-origin")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path == "/row":
            with open(ROWS, "a") as f:
                f.write(json.dumps(json.loads(body)) + "\n")
        elif self.path.startswith("/beacon/"):
            BEACONS[self.path.removeprefix("/beacon/")] = len(body)
        self.reply(b"{}")

    def do_GET(self):
        if self.path.startswith("/seen/"):
            return self.reply(json.dumps({"bytes": BEACONS.get(self.path.removeprefix("/seen/"))}).encode())
        super().do_GET()

    def reply(self, body):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


root, cert, key, port, ROWS = sys.argv[1:]
server = http.server.ThreadingHTTPServer(("0.0.0.0", int(port)), partial(Handler, directory=root))
if cert != "-":
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    server.socket = tls.wrap_socket(server.socket, server_side=True)
server.serve_forever()
