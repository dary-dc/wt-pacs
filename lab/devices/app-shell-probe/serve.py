#!/usr/bin/env python3
"""Serves page/ at /coop/ (the client's isolation headers) and /dip/ (those plus Document-Isolation-Policy),
at /stream/ a body written in chunks with pauses and at /held/ one written then paused before its end, as the app's
are, and at /frame/<bytes> one frame a response.

With --echo-port, also a loopback WebSocket echo for the desktop smoke test, where no app runs one; it answers a text
ask as the app's does (Ask.kt).
"""
import argparse
import base64
import hashlib
import http.server
import socketserver
import ssl
import struct
import threading
import time
from functools import partial
from pathlib import Path

PAGE = Path(__file__).resolve().parent / "page"
CLIENT_HEADERS = {
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Embedder-Policy": "require-corp",
    "Cross-Origin-Resource-Policy": "same-origin",
}
DIP_HEADER = {"Document-Isolation-Policy": "isolate-and-require-corp"}
STREAM_CHUNK_BYTES, STREAM_CHUNKS, STREAM_PAUSE_S = 64 << 10, 16, 0.1
HELD_BYTES, HELD_PAUSE_S = 100 << 10, 2.0
FRAME_MAX_BYTES = 4 << 20
PEER_TIMEOUT_S = 30


class Page(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        prefix, _, rest = self.path.lstrip("/").partition("/")
        if prefix == "stream":
            return self.stream()
        if prefix == "held":
            return self.held()
        if prefix == "frame" and rest.isdigit() and int(rest) <= FRAME_MAX_BYTES:
            return self.body([b"\0" * int(rest)])
        if prefix not in ("coop", "dip"):
            return self.send_error(404)
        self.headers_extra = CLIENT_HEADERS | (DIP_HEADER if prefix == "dip" else {})
        self.path = "/" + rest
        super().do_GET()

    def stream(self):
        self.body(bytes([i]) * STREAM_CHUNK_BYTES for i in range(STREAM_CHUNKS))

    def held(self):
        self.body([b"\0" * HELD_BYTES], pause_after=HELD_PAUSE_S)

    def body(self, chunks, pause_after=0.0):
        self.headers_extra = CLIENT_HEADERS
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.end_headers()
        for i, chunk in enumerate(chunks):
            if i:
                time.sleep(STREAM_PAUSE_S)
            self.wfile.write(chunk)
            self.wfile.flush()
        time.sleep(pause_after)

    def end_headers(self):
        for name, value in getattr(self, "headers_extra", {}).items():
            self.send_header(name, value)
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        return


class Echo(socketserver.StreamRequestHandler):
    def handle(self):
        lines = iter(self.rfile.readline, b"\r\n")
        key = next(l.split(b":", 1)[1].strip() for l in lines if l.lower().startswith(b"sec-websocket-key:"))
        for _ in lines:
            pass
        accept = base64.b64encode(hashlib.sha1(key + b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11").digest())
        self.wfile.write(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                         b"Sec-WebSocket-Accept: " + accept + b"\r\n\r\n")
        message, message_opcode = b"", 0
        while True:
            head = self.rfile.read(2)
            if len(head) < 2:
                return
            b0, b1 = head
            length = b1 & 0x7F
            if length == 126:
                (length,) = struct.unpack("!H", self.rfile.read(2))
            elif length == 127:
                (length,) = struct.unpack("!Q", self.rfile.read(8))
            mask = self.rfile.read(4)
            masked = int.from_bytes(self.rfile.read(length), "big")
            payload = (masked ^ int.from_bytes((mask * (length // 4 + 1))[:length], "big")).to_bytes(length, "big")
            opcode = b0 & 0x0F
            if opcode == 0x8:
                return self.send(opcode, payload)
            message_opcode = opcode or message_opcode
            message += payload
            if b0 & 0x80:
                ask = parse_ask(message) if message_opcode == 0x1 else None
                if ask:
                    frames, frame_bytes, message_bytes = ask
                    for _ in range(frames):
                        for offset in range(0, frame_bytes, message_bytes):
                            self.send(0x2, bytes(min(message_bytes, frame_bytes - offset)))
                else:
                    self.send(message_opcode, message)
                message = b""

    def send(self, opcode, payload):
        n = len(payload)
        if n < 126:
            header = struct.pack("!BB", 0x80 | opcode, n)
        elif n < 65536:
            header = struct.pack("!BBH", 0x80 | opcode, 126, n)
        else:
            header = struct.pack("!BBQ", 0x80 | opcode, 127, n)
        self.wfile.write(header + payload)


class TlsServer(http.server.ThreadingHTTPServer):
    def __init__(self, address, handler, context):
        super().__init__(address, handler)
        self.context = context

    def finish_request(self, request, client_address):
        request.settimeout(PEER_TIMEOUT_S)
        try:
            tls = self.context.wrap_socket(request, server_side=True)
        except OSError:
            return
        with tls:
            super().finish_request(tls, client_address)


def parse_ask(text):
    """`<link> <frames> <frameBytes> <messageBytes> <busyMs>` -> (frames, frameBytes, messageBytes), or None."""
    words = text.decode(errors="replace").split(" ")
    if len(words) != 5 or not all(w.isdigit() for w in words[1:]):
        return None
    frames, frame_bytes, message_bytes, _ = map(int, words[1:])
    return (frames, frame_bytes, message_bytes) if min(frames, frame_bytes, message_bytes) > 0 else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8460)
    parser.add_argument("--bind", default="127.0.0.1")
    parser.add_argument("--cert", help="PEM certificate chain: serves https, as a phone's typed URL needs")
    parser.add_argument("--key", help="PEM private key for --cert")
    parser.add_argument("--echo-port", type=int)
    parser.add_argument("--for", dest="seconds", type=float, help="stop after this many seconds")
    args = parser.parse_args()
    if args.echo_port:
        echo = socketserver.ThreadingTCPServer(("127.0.0.1", args.echo_port), Echo)
        threading.Thread(target=echo.serve_forever, daemon=True).start()
    handler = partial(Page, directory=str(PAGE))
    if args.cert:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(args.cert, args.key)
        server = TlsServer((args.bind, args.port), handler, context)
    else:
        server = http.server.ThreadingHTTPServer((args.bind, args.port), handler)
    print(f"{'https' if args.cert else 'http'}://{args.bind}:{args.port}/coop/index.html", flush=True)
    if args.seconds:
        threading.Timer(args.seconds, server.shutdown).start()
    server.serve_forever()


if __name__ == "__main__":
    main()
