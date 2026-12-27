"""The runner's side: this directory over HTTP on 8000, and on 8001 a WebSocket that sends one binary message."""
import base64
import hashlib
import http.server
import socketserver
import sys
import threading
from pathlib import Path

MESSAGE = bytes([1, 2, 3, 250])


class Socket(socketserver.BaseRequestHandler):
    def handle(self):
        head = b""
        while b"\r\n\r\n" not in head:
            head += self.request.recv(4096)
        key = next(l.split(b":", 1)[1].strip() for l in head.split(b"\r\n") if l.lower().startswith(b"sec-websocket-key:"))
        accept = base64.b64encode(hashlib.sha1(key + b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11").digest())
        self.request.sendall(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                             b"Sec-WebSocket-Accept: " + accept + b"\r\n\r\n")
        self.request.sendall(bytes([0x82, len(MESSAGE)]) + MESSAGE)
        print("ws: sent", list(MESSAGE), flush=True)
        self.request.recv(4096)


def main(root):
    handler = lambda *a: http.server.SimpleHTTPRequestHandler(*a, directory=root)
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    for port, h in ((8000, handler), (8001, Socket)):
        threading.Thread(target=socketserver.ThreadingTCPServer(("0.0.0.0", port), h).serve_forever, daemon=True).start()
    threading.Event().wait()


if __name__ == "__main__":
    main(str(Path(sys.argv[1]).resolve()))
