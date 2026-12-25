#!/usr/bin/env python3
"""A WebTransport server for the features probe: on each bidirectional stream the page writes a big-endian u64 N, the
server answers N bytes, byte i being i % 251, and ends the stream. wt_server.py CERT KEY PORT [--max-sessions]
(--max-sessions adds wtransport's SETTINGS_WEBTRANSPORT_MAX_SESSIONS; features-by-route/probe.md §Protocol 2)"""
import asyncio
import logging
import sys

from aioquic.asyncio import QuicConnectionProtocol, serve
from aioquic.h3.connection import H3_ALPN, H3Connection
from aioquic.h3.events import HeadersReceived, WebTransportStreamDataReceived
from aioquic.quic.configuration import QuicConfiguration
from aioquic.quic.events import ConnectionTerminated, HandshakeCompleted, ProtocolNegotiated

PATTERN = bytes(range(251)) * 4096
COUNT_BYTES = 8
WEBTRANSPORT_MAX_SESSIONS = 0xC671706A  # draft-ietf-webtrans-http3-07 to -12


class SessionsH3(H3Connection):
    def _get_local_settings(self):
        return {**super()._get_local_settings(), WEBTRANSPORT_MAX_SESSIONS: 1}


def answer(n):
    """The first n bytes of the repeating pattern, in pieces that each start at a multiple of 251."""
    while n > 0:
        piece = PATTERN[: min(n, len(PATTERN))]
        n -= len(piece)
        yield piece


class Handler(QuicConnectionProtocol):
    h3_class = H3Connection

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.h3 = None
        self.settings_logged = False
        self.asked = {}  # stream id: the count's bytes so far, None once answered

    def quic_event_received(self, event):
        if isinstance(event, ProtocolNegotiated):
            print(f"alpn chosen, {event.alpn_protocol}", flush=True)
            if event.alpn_protocol in H3_ALPN:
                self.h3 = self.h3_class(self._quic, enable_webtransport=True)
        if isinstance(event, HandshakeCompleted):
            print("handshake completed, the client's Finished verified", flush=True)
        if isinstance(event, ConnectionTerminated):
            print(f"closed, code 0x{event.error_code:x}, frame {event.frame_type}, reason {event.reason_phrase!r}", flush=True)
        if self.h3 is None:
            return
        events = self.h3.handle_event(event)
        if self.h3.received_settings is not None and not self.settings_logged:
            self.settings_logged = True
            print("client settings", {f"0x{k:x}": v for k, v in self.h3.received_settings.items()}, flush=True)
        for e in events:
            if isinstance(e, HeadersReceived):
                h = dict(e.headers)
                print("request", {k.decode(): v.decode(errors="replace") for k, v in h.items()}, flush=True)
                ok = h.get(b":method") == b"CONNECT" and h.get(b":protocol") == b"webtransport"
                self.h3.send_headers(e.stream_id, [(b":status", b"200" if ok else b"404"), (b"sec-webtransport-http3-draft", b"draft02")],
                                     end_stream=not ok)
            elif isinstance(e, WebTransportStreamDataReceived):
                if self.asked.get(e.stream_id, b"") is None:
                    continue
                got = self.asked[e.stream_id] = self.asked.get(e.stream_id, b"") + e.data
                if len(got) >= COUNT_BYTES:
                    self.asked[e.stream_id] = None
                    pieces = list(answer(int.from_bytes(got[:COUNT_BYTES], "big")))
                    for i, piece in enumerate(pieces):
                        self._quic.send_stream_data(e.stream_id, piece, end_stream=i == len(pieces) - 1)
        self.transmit()


async def main(cert, key, port, *flags):
    logging.basicConfig(level=logging.INFO, format="%(name)s %(message)s")
    if "--max-sessions" in flags:
        Handler.h3_class = SessionsH3
    config = QuicConfiguration(alpn_protocols=H3_ALPN, is_client=False, max_datagram_frame_size=65536)
    config.load_cert_chain(cert, key)
    await serve("0.0.0.0", int(port), configuration=config, create_protocol=Handler)
    print(f"webtransport on udp {port}, settings {Handler.h3_class.__name__}", flush=True)
    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main(*sys.argv[1:]))
