"""What the viewer's lab hooks post (lab/viewer/levers.js, `?post=`), each body kept as DIR/<visit>/<what>.json with the
laptop's time it arrived; every arm posts here, so none reads its result another way.

  python3 -I collect.py DIR --bind ADDR --port PORT      prints port=PORT once listening
"""
import argparse
import json
import re
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PATH = re.compile(r"^/([0-9]+-[a-z-]+)/(hello|filled|result)$")


def handler(root: Path):
    class Collect(BaseHTTPRequestHandler):
        def do_POST(self):
            m = PATH.match(self.path)
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            if not m:
                self.send_response(404)
            else:
                (root / m[1]).mkdir(parents=True, exist_ok=True)
                kept = {"at_ms": round(time.time() * 1000), "body": json.loads(body) if body else None}
                (root / m[1] / f"{m[2]}.json").write_text(json.dumps(kept))
                self.send_response(204)
            # The page's fetch is a CORS one; the answer is not read, only allowed.
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()

        def log_message(self, *_):
            pass

    return Collect


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("dir", type=Path)
    parser.add_argument("--bind", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=0)
    a = parser.parse_args()
    server = ThreadingHTTPServer((a.bind, a.port), handler(a.dir))
    print(f"port={server.server_address[1]}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
