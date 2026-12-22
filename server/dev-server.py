#!/usr/bin/env python3
"""Minimal static host for the viewer at /, the harness, WASM pkg, series metadata, and dev-transport.json."""

import argparse
import ipaddress
import json
import re
import ssl
import subprocess
import sys
import threading
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote

ROOT = Path(__file__).resolve().parents[1]
# What the pages fetch; the rest of the checkout holds the dev key and .git. deploy/README.md
SERVED = {"client", "fixtures", "lab"}
# A re-packed catalog or an edited page must not be read stale from a heuristic cache.
REVALIDATED = {"text/html", "application/json"}


def policy(host: str) -> str:
    """The viewer's policy as deploy/nginx sends it, but connecting anywhere on loopback, where the lab's relays
    listen, and on the address the page is served from."""
    hosts = " ".join(f"{scheme}://{h}:*" for h in dict.fromkeys(["127.0.0.1", host]) for scheme in ("http", "https", "wss"))
    return (
        "default-src 'self'; script-src 'self' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
        f"connect-src 'self' {hosts}; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
    )


VIEWER = {"/", "/client/viewer/index.html"}
# Under --series-dir, a series by its id: client/README.md §The viewer, *Several series*.
BY_ID = re.compile(r"/series/([A-Za-z0-9_-]+)/metadata|/wt/([A-Za-z0-9_-]+)/dev-transport\.json")


class Handler(SimpleHTTPRequestHandler):
    series_name: str = "us_cine_smoke"
    metadata: Path | None = None
    transport: Path | None = None
    # An optimal-quality series' exact series, by the id its metadata names: client/README.md §Optimal quality, exact on request
    exact: dict[str, Path] = {}
    series_dir: Path | None = None
    log_requests = False
    revalidate = False
    csp = policy("127.0.0.1")
    # Where visit reports are appended, as deploy/nginx/visit-report.conf keeps them; None: not offered.
    visit_reports: Path | None = None
    visit_lock = threading.Lock()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def translate_path(self, path: str) -> str:
        path, _, query = path.partition("?")
        path = unquote(path)
        if path == "/":
            # A host of several series opens on their list: client/README.md §The viewer, *Several series*.
            page = "list" if self.series_dir and not parse_qs(query).get("series") else "index"
            return super().translate_path(f"/client/viewer/{page}.html")
        if path in self.exact:
            return str(self.exact[path])
        if self.series_dir and path == "/series/index.json":
            return str(self.series_dir / "index.json")
        if self.series_dir and (m := BY_ID.fullmatch(path)):
            return str(self.series_dir / (m[1] or m[2]) / ("metadata.json" if m[1] else "dev-transport.json"))
        if path.startswith("/series/metadata"):
            return str(self.metadata or ROOT / "fixtures" / self.series_name / "metadata.json")
        if path.startswith("/wt/dev-transport.json"):
            return str(self.transport or ROOT / "client" / "dev-transport.json")
        if path == "/harness" or path.startswith("/harness/"):
            rel = path[len("/harness") :].lstrip("/") or "index.html"
            return super().translate_path("/lab/harness/" + rel)
        return super().translate_path(path)

    def do_POST(self):
        if not self.visit_reports or self.path != "/visit-report":
            return self.send_error(404)
        origin = self.headers.get("Origin")
        if origin and re.sub(r"^https?://", "", origin) != self.headers.get("Host"):
            return self.send_error(403)
        size = int(self.headers.get("Content-Length") or 0)
        if size > 16 * 1024:
            return self.send_error(413)
        body = self.rfile.read(size).decode("utf-8", "replace")
        # An automated visit is not kept: docs/adr/telemetry-in-production.md §8.
        if re.fullmatch(r'\{"schema":4,(?!"from":"automated")[^\x00-\x1f]*\}', body):
            line = json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "report": body})
            with self.visit_lock, self.visit_reports.open("a") as f:
                f.write(line + "\n")
        self.send_response(204)
        self.end_headers()

    def send_head(self):
        if self.visit_reports and self.path == "/visit-report":
            self.send_response(204)
            self.end_headers()
            return None
        if self.log_requests:
            # One write per line: `print` writes the newline apart, and the threads' lines interleaved.
            print(f"GET {self.path}\n", end="", flush=True)
        path = Path(self.translate_path(self.path))
        if path in (self.metadata, self.transport, *self.exact.values()) or self.by_id(path):
            return super().send_head()
        top = path.relative_to(ROOT).parts[:1] if path.is_relative_to(ROOT) else ()
        if not top or top[0] not in SERVED:
            self.send_error(404)
            return None
        return super().send_head()

    def by_id(self, path: Path) -> bool:
        """One of the files a series is served by under --series-dir, and none of the bundles beside them."""
        sd = self.series_dir
        return sd is not None and ((path.parent == sd and path.name == "index.json")
                                   or (path.parent.parent == sd and path.name in ("metadata.json", "dev-transport.json")))

    def send_header(self, keyword, value):
        super().send_header(keyword, value)
        if keyword.lower() == "content-type" and (self.revalidate or value.split(";")[0].strip() in REVALIDATED):
            super().send_header("Cache-Control", "no-cache")

    def end_headers(self):
        # Cross-origin isolation sets the clock floor: docs/rig-limits.md §6.
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        # The viewer's page alone: the lab's pages share its workers and run inline scripts.
        if unquote(self.path.split("?", 1)[0]) in VIEWER:
            self.send_header("Content-Security-Policy", self.csp)
        super().end_headers()

    def log_message(self, fmt, *args):
        return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765, help="0 picks a free one")
    parser.add_argument("--bind", type=ipaddress.IPv4Address, default=ipaddress.IPv4Address("127.0.0.1"),
                        help="the address to serve on, the laptop's toward a phone (README.md §Demo)")
    parser.add_argument("--series", default="us_cine_smoke")
    parser.add_argument("--metadata", type=Path, help="serve this file as /series/metadata, in place of the series'")
    parser.add_argument("--transport", type=Path, help="serve this file as /wt/dev-transport.json")
    parser.add_argument("--exact-metadata", type=Path, help="a lossy --metadata's exact series: its metadata")
    parser.add_argument("--exact-transport", type=Path, help="and the transport file of the server that serves it")
    parser.add_argument("--level-metadata", type=Path, help="and its level series' (client/README.md §Deliveries): its metadata")
    parser.add_argument("--level-transport", type=Path, help="and the transport file of the server that serves it")
    parser.add_argument("--series-dir", type=Path,
                        help="serve each series scripts/series-root.sh wrote here by its id, ?series=<id>, and their list at /")
    parser.add_argument("--revalidate", action="store_true",
                        help="no-cache on every response, modules too: docs/client/evidence/stale-client-code.md")
    parser.add_argument("--visit-reports", type=Path, help="offer visit reports and append them here (deploy/README.md §Visit reports)")
    parser.add_argument("--log-requests", action="store_true", help="print each path asked for (client/viewer/check.mjs)")
    parser.add_argument("--cert", type=Path, help="a PEM certificate chain: serve https, as a phone's page on a named host needs")
    parser.add_argument("--key", type=Path, help="the private key of --cert")
    args = parser.parse_args()
    if bool(args.cert) != bool(args.key):
        parser.error("--cert and --key go together")
    if args.bind.is_unspecified:
        parser.error("--bind takes one address: 0.0.0.0 would serve the page on every network the host is on")
    if not args.transport:
        # The page dials the dev certificate's hash: one made, or renewed when it ends within a day.
        subprocess.run([ROOT / "server/scripts/gen_dev_cert.sh", "--if-needed"], check=True, stdout=sys.stderr)
    Handler.series_name = args.series
    Handler.metadata = args.metadata and args.metadata.resolve()
    Handler.transport = args.transport and args.transport.resolve()
    Handler.log_requests = args.log_requests
    Handler.revalidate = args.revalidate
    Handler.visit_reports = args.visit_reports and args.visit_reports.resolve()
    Handler.series_dir = args.series_dir and args.series_dir.resolve()
    Handler.csp = policy(str(args.bind))
    if args.exact_metadata or args.exact_transport:
        if not (args.metadata and args.exact_metadata and args.exact_transport):
            parser.error("--exact-metadata and --exact-transport go together, with a lossy --metadata")
        sid = json.loads(args.metadata.read_text()).get("exactSeries")
        if not sid:
            parser.error(f"{args.metadata} names no exactSeries")
        Handler.exact = {f"/series/{sid}/metadata": args.exact_metadata.resolve(), f"/wt/{sid}/dev-transport.json": args.exact_transport.resolve()}
        if args.level_metadata or args.level_transport:
            if not (args.level_metadata and args.level_transport):
                parser.error("--level-metadata and --level-transport go together")
            Handler.exact |= {f"/series/{sid}-level/metadata": args.level_metadata.resolve(), f"/wt/{sid}-level/dev-transport.json": args.level_transport.resolve()}
    elif args.level_metadata or args.level_transport:
        parser.error("--level-metadata and --level-transport need the exact series' --exact-metadata and --exact-transport")
    server = ThreadingHTTPServer((str(args.bind), args.port), Handler)
    if args.cert:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(args.cert, args.key)
        # The handshake in the request's own thread: one silent connection must not hold the accepting loop.
        server.socket = context.wrap_socket(server.socket, server_side=True, do_handshake_on_connect=False)
    port = server.server_address[1]
    print(f"port={port} {'https' if args.cert else 'http'}://{args.bind}:{port}/ series={args.series}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
