"""The probe's page over https, isolated under /iso/ as the app's scheme handler does: serve.py DIR CERT KEY PORT."""
import http.server, ssl, sys
from functools import partial

ISOLATION = {"Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Embedder-Policy": "require-corp"}


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".js": "text/javascript", ".mjs": "text/javascript", ".wasm": "application/wasm"}

    def translate_path(self, path):
        return super().translate_path(path.removeprefix("/iso"))

    def end_headers(self):
        if self.path.startswith("/iso/"):
            for k, v in ISOLATION.items():
                self.send_header(k, v)
        super().end_headers()


root, cert, key, port = sys.argv[1:]
tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
tls.load_cert_chain(cert, key)
server = http.server.ThreadingHTTPServer(("0.0.0.0", int(port)), partial(Handler, directory=root))
server.socket = tls.wrap_socket(server.socket, server_side=True)
server.serve_forever()
