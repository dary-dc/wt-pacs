"""A static HTTP/3 server on loopback that logs each request's range and counts every UDP byte it sends."""

import argparse
import asyncio
import hashlib
import json
import mimetypes
import os
import time

from aioquic.asyncio import QuicConnectionProtocol, serve
from aioquic.h3.connection import H3_ALPN, H3Connection
from aioquic.h3.events import HeadersReceived
from aioquic.quic.configuration import QuicConfiguration
from aioquic.quic.events import ProtocolNegotiated, StreamReset

SENT = {"udp": 0}


def log(row):
    print(json.dumps({"t": round(time.time(), 3), **row}), flush=True)


def parse_range(value, size):
    start, _, end = value.removeprefix("bytes=").partition("-")
    if not start:
        return size - int(end), size - 1
    return int(start), min(int(end) if end else size - 1, size - 1)


class Counting:
    def __init__(self, transport):
        self.transport = transport

    def sendto(self, data, addr):
        SENT["udp"] += len(data)
        self.transport.sendto(data, addr)


class Handler(QuicConnectionProtocol):
    def __init__(self, *args, root, **kwargs):
        super().__init__(*args, **kwargs)
        self.root = root
        self.h3 = None

    def connection_made(self, transport):
        super().connection_made(Counting(transport))

    def quic_event_received(self, event):
        if isinstance(event, ProtocolNegotiated) and event.alpn_protocol in H3_ALPN:
            self.h3 = H3Connection(self._quic)
        if isinstance(event, StreamReset):
            log({"reset": event.stream_id})
        if self.h3 is None:
            return
        for h3_event in self.h3.handle_event(event):
            if isinstance(h3_event, HeadersReceived):
                self.answer(h3_event.stream_id, dict(h3_event.headers))

    def answer(self, stream_id, headers):
        path = headers[b":path"].decode().split("?")[0]
        file = os.path.realpath(os.path.join(self.root, path.lstrip("/")))
        if not file.startswith(self.root) or not os.path.isfile(file):
            return self.send(stream_id, 404, {}, b"", {"path": path})
        size = os.path.getsize(file)
        stat = os.stat(file)
        etag = '"' + hashlib.sha1(f"{size}-{stat.st_mtime_ns}".encode()).hexdigest()[:16] + '"'
        common = {
            "content-type": mimetypes.guess_type(file)[0] or "application/octet-stream",
            "etag": etag,
            "cache-control": "no-cache",
            "accept-ranges": "bytes",
        }
        asked = headers.get(b"range", b"").decode()
        if headers.get(b"if-none-match", b"").decode() == etag:
            return self.send(stream_id, 304, common, b"", {"path": path, "range": asked})
        with open(file, "rb") as f:
            body = f.read()
        if asked:
            start, end = parse_range(asked, size)
            common["content-range"] = f"bytes {start}-{end}/{size}"
            return self.send(stream_id, 206, common, body[start:end + 1], {"path": path, "range": asked})
        self.send(stream_id, 200, common, body, {"path": path})

    def send(self, stream_id, status, headers, body, row):
        fields = [(b":status", str(status).encode()), (b"content-length", str(len(body)).encode())]
        fields += [(k.encode(), v.encode()) for k, v in headers.items()]
        self.h3.send_headers(stream_id, fields)
        self.h3.send_data(stream_id, body, end_stream=True)
        self.transmit()
        log({**row, "stream": stream_id, "status": status, "queued": len(body)})


async def main(args):
    config = QuicConfiguration(alpn_protocols=H3_ALPN, is_client=False, max_datagram_frame_size=65536)
    config.load_cert_chain(args.cert, args.key)
    root = os.path.realpath(args.root)
    await serve(args.host, args.port, configuration=config,
                create_protocol=lambda *a, **k: Handler(*a, root=root, **k))
    log({"listening": args.port})
    while True:
        with open(args.sent + ".tmp", "w") as f:
            f.write(str(SENT["udp"]))
        os.replace(args.sent + ".tmp", args.sent)
        await asyncio.sleep(0.05)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--cert", required=True)
    parser.add_argument("--key", required=True)
    parser.add_argument("--sent", required=True, help="file rewritten with the UDP bytes sent so far")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=4433)
    asyncio.run(main(parser.parse_args()))
