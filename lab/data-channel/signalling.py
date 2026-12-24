#!/usr/bin/env python3
"""The offers and answers between the data channel's page and its peer, and the peer's event rows.
docs/transport/evidence/data-channel-switch.md. Standard library only.

  signalling.py [--port 8793] [--log peer.jsonl]

POST /offer?pc=ID&n=N (body: SDP)    GET /offers?after=K -> [{pc, n, sdp}] from the K-th on
POST /answer?pc=ID&n=N (body: SDP)   GET /answer?pc=ID&n=N -> the SDP, or 204 while there is none
POST /log (body: one JSON object)    -> a line of --log, stamped `unix_ms` here
"""
import argparse
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


class Relay:
    def __init__(self, log=None):
        self.lock = threading.Lock()
        self.offers = []
        self.answers = {}
        self.log = log

    def handle(self, method, path, query, body):
        """(status, content type, bytes) for one request."""
        key = (query.get("pc", [""])[0], query.get("n", [""])[0])
        with self.lock:
            if method == "POST" and path == "/offer":
                self.offers.append({"pc": key[0], "n": int(key[1]), "sdp": body.decode()})
                return 204, None, b""
            if method == "GET" and path == "/offers":
                after = int(query.get("after", ["0"])[0])
                return 200, "application/json", json.dumps(self.offers[after:]).encode()
            if method == "POST" and path == "/answer":
                self.answers[key] = body
                return 204, None, b""
            if method == "GET" and path == "/answer":
                return (200, "application/sdp", self.answers[key]) if key in self.answers else (204, None, b"")
            if method == "POST" and path == "/log" and self.log:
                row = {"unix_ms": round(time.time() * 1000), **json.loads(body)}
                self.log.write(json.dumps(row) + "\n")
                self.log.flush()
                return 204, None, b""
        return 404, None, b""


def handler(relay):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, method):
            url = urlsplit(self.path)
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            status, kind, out = relay.handle(method, url.path, parse_qs(url.query), body)
            self.send_response(status)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "no-store")
            if kind:
                self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def do_GET(self):
            self.reply("GET")

        def do_POST(self):
            self.reply("POST")

        def log_message(self, *_):
            pass

    return Handler


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", type=int, default=8793)
    ap.add_argument("--log", help="the peer's rows, one JSON line each")
    a = ap.parse_args(argv)
    relay = Relay(open(a.log, "a") if a.log else None)
    ThreadingHTTPServer(("127.0.0.1", a.port), handler(relay)).serve_forever()


if __name__ == "__main__":
    main()
