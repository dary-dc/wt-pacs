"""The Mac's end of cell.js's rows: each POST's body, stamped on arrival, one line in ROWS.

    python3 -I cell_report.py ADDR PORT CERT KEY ROWS
"""
import json
import ssl
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock

addr, port, cert, key, rows = sys.argv[1:]
lock = Lock()


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            row = json.loads(body)
        except ValueError:
            row = {"unread": body.decode(errors="replace")[:2000]}
        row = {"got": int(time.time() * 1000), "from": self.headers.get("Origin"), **row}
        with lock, open(rows, "a") as f:
            f.write(json.dumps(row) + "\n")
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

    def log_message(self, fmt, *args):
        return


server = ThreadingHTTPServer((addr, int(port)), Handler)
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain(cert, key)
server.socket = context.wrap_socket(server.socket, server_side=True)
print(f"report=https://{addr}:{port}/", flush=True)
server.serve_forever()
