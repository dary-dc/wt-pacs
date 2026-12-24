#!/usr/bin/env python3
"""python3 server/dev-server.test.py — what dev-server.py serves, and how a browser may cache it."""

import importlib.util
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from contextlib import contextmanager
from http.server import ThreadingHTTPServer
from pathlib import Path

spec = importlib.util.spec_from_file_location("dev_server", Path(__file__).with_name("dev-server.py"))
dev_server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dev_server)


class DevServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        for rel, body in {
            "server/dev-cert/key.pem": "KEY",
            ".git/config": "[core]",
            "README.md": "readme",
            "client/page.html": "<p>page",
            "client/viewer/index.html": "<p>viewer",
            "client/viewer/list.html": "<p>list",
            "client/module.js": "export {};",
            "lab/bench.html": "<p>bench",
            "lab/harness/cell.html": "<p>cell",
            "fixtures/us_cine_smoke/metadata.json": '{"frameCount": 1}',
        }.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(body)
        dev_server.ROOT = root
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), dev_server.Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def get(self, path):
        try:
            with urllib.request.urlopen(self.base + path) as r:
                return r.status, r.headers, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.headers, b""

    def test_the_dev_key_and_git_are_refused(self):
        """Nothing outside what the pages fetch answers: not the dev key, not .git, not the checkout's files."""
        for path in ["/server/dev-cert/key.pem", "/.git/config", "/README.md", "/client/../server/dev-cert/key.pem"]:
            with self.subTest(path=path):
                status, _, body = self.get(path)
                self.assertEqual(status, 404)
                self.assertNotIn(b"KEY", body)

    def test_what_the_pages_fetch_is_served(self):
        """The page trees and the aliased metadata still answer."""
        for path in ["/client/page.html", "/client/module.js", "/lab/bench.html", "/series/metadata"]:
            with self.subTest(path=path):
                self.assertEqual(self.get(path)[0], 200)

    def test_the_harness_answers_at_its_own_path_alone(self):
        """The lab's harness is `/lab/harness/`; the retired `/harness/` alias answers 404."""
        self.assertEqual(self.get("/lab/harness/cell.html")[0], 200)
        for path in ["/harness/cell.html", "/harness/", "/harness"]:
            with self.subTest(path=path):
                self.assertEqual(self.get(path)[0], 404)

    def post(self, path, body, origin=None):
        headers = {"Content-Type": "text/plain", **({"Origin": origin} if origin else {})}
        try:
            with urllib.request.urlopen(urllib.request.Request(self.base + path, data=body, headers=headers)) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code

    def test_visit_reports_offered_and_kept_only_when_asked(self):
        """Without --visit-reports the endpoint is 404 both ways; with it a GET offers, and a report from no Origin or the page's own is one
        more line `{at, report}`, 16 KiB the widest; over 16 KiB, another site's Origin, a control byte or a body that is not a report is not kept."""
        self.assertEqual(self.get("/visit-report")[0], 404)
        self.assertEqual(self.post("/visit-report", b"{}"), 404)
        kept = Path(self.tmp.name) / "visits.log"
        dev_server.Handler.visit_reports = kept
        try:
            self.assertEqual(self.get("/visit-report")[0], 204)
            self.assertFalse(kept.exists())
            report = b'{"schema":6,"from":"user","a":"\\"}\\n{\\"b\\":1}"}'
            self.assertEqual(self.post("/visit-report", report, origin=self.base), 204)
            self.assertEqual(self.post("/visit-report", b'{"schema":6,"a":"' + b"x" * 16384 + b'"}'), 413)
            self.assertEqual(self.post("/visit-report", report, origin="https://elsewhere.example"), 403)
            self.assertEqual(self.post("/visit-report", b'{"schema":6,"a":"\x01"}'), 204)
            self.assertEqual(self.post("/visit-report", b"{}"), 204)
            self.assertEqual(self.post("/elsewhere", report), 404)
            self.assertEqual(self.post("/visit-report", b'{"schema":6}'), 204)
            widest = b'{"schema":6,"a":"' + b"x" * (16 * 1024 - 19) + b'"}'
            self.assertEqual(self.post("/visit-report", widest), 204)
            lines = kept.read_text().splitlines()
            self.assertEqual(len(lines), 2)
            self.assertEqual(dev_server.json.loads(lines[1])["report"], widest.decode())
            line = dev_server.json.loads(lines[0])
            self.assertEqual(list(line), ["at", "report"])
            self.assertEqual(line["report"], report.decode())
        finally:
            dev_server.Handler.visit_reports = None

    def test_visit_reports_of_schema_6_kept_and_no_other(self):
        """The page's schema lands and no other does, schemas 1 to 4 included: a reload ends an older page here, unlike the deploy's filter;
        an automated visit is not kept, a team's is."""
        kept = Path(self.tmp.name) / "schemas.log"
        dev_server.Handler.visit_reports = kept
        try:
            for schema in (1, 2, 3, 4, 5, 6, 13, 0):
                self.assertEqual(self.post("/visit-report", b'{"schema":%d,"a":1}' % schema), 204)
            for who in (b"automated", b"team", b"user"):
                self.assertEqual(self.post("/visit-report", b'{"schema":6,"from":"%s","a":1}' % who), 204)
            reports = [dev_server.json.loads(line)["report"] for line in kept.read_text().splitlines()]
            self.assertEqual(reports, ['{"schema":6,"a":1}', '{"schema":6,"from":"team","a":1}', '{"schema":6,"from":"user","a":1}'])
        finally:
            dev_server.Handler.visit_reports = None

    def test_the_viewer_is_the_root_page(self):
        """`/` is the viewer, isolated and revalidated like any page."""
        status, headers, body = self.get("/")
        self.assertEqual((status, body), (200, b"<p>viewer"))
        self.assertEqual(headers.get("Cross-Origin-Embedder-Policy"), "require-corp")
        self.assertEqual(headers.get("Cache-Control"), "no-cache")

    def test_metadata_and_transport_given_by_path(self):
        """`--metadata` and `--transport` serve files from anywhere under their two names, and nothing beside them."""
        with tempfile.TemporaryDirectory() as other:
            meta, transport = Path(other) / "m.json", Path(other) / "t.json"
            meta.write_text('{"frameCount": 7}')
            transport.write_text('{"wt_url": "x"}')
            (Path(other) / "secret.txt").write_text("SECRET")
            dev_server.Handler.metadata, dev_server.Handler.transport = meta, transport
            try:
                self.assertEqual(self.get("/series/metadata")[2], b'{"frameCount": 7}')
                self.assertEqual(self.get("/wt/dev-transport.json")[2], b'{"wt_url": "x"}')
                self.assertEqual(self.get(f"/{other}/secret.txt")[0], 404)
            finally:
                dev_server.Handler.metadata = dev_server.Handler.transport = None

    def test_an_exact_series_by_its_id(self):
        """An optimal-quality series' exact series answers under the id its metadata names, and no other id does."""
        with tempfile.TemporaryDirectory() as other:
            meta, transport = Path(other) / "m.json", Path(other) / "t.json"
            meta.write_text('{"frameCount": 7}')
            transport.write_text('{"wt_url": "y"}')
            dev_server.Handler.exact = {"/series/s1/metadata": meta, "/wt/s1/dev-transport.json": transport}
            try:
                self.assertEqual(self.get("/series/s1/metadata")[2], b'{"frameCount": 7}')
                self.assertEqual(self.get("/wt/s1/dev-transport.json")[2], b'{"wt_url": "y"}')
                self.assertEqual(self.get("/wt/s2/dev-transport.json")[0], 404)
            finally:
                dev_server.Handler.exact = {}

    def test_a_host_of_one_series_opens_it(self):
        """Without --series-dir `/` is the viewer, whatever the query."""
        for path in ["/", "/?telemetry=1"]:
            with self.subTest(path=path):
                self.assertEqual(self.get(path)[2], b"<p>viewer")

    def test_several_series_by_id(self):
        """Under --series-dir each series scripts/series-root.sh wrote answers by its id, with the list of ids; an
        unknown id, a dotted one, the bundles and the server's tree do not."""
        with tempfile.TemporaryDirectory() as other:
            studies, out = Path(other) / "studies", dev_server.ROOT / "target/several"
            studies.mkdir()
            for sid, n in [("a1", 3), ("b-2", 5)]:
                (studies / f"{sid}.sbnd").write_text("BUNDLE")
                (studies / f"{sid}.metadata.json").write_text(f'{{"frameCount": {n}}}')
            (studies / "lone.sbnd").write_text("BUNDLE")
            for sid in ["a.1", "x" * 23]:
                (studies / f"{sid}.sbnd").write_text("BUNDLE")
                (studies / f"{sid}.metadata.json").write_text('{"frameCount": 1}')
            root = subprocess.run(["sh", str(Path(__file__).parents[1] / "scripts/series-root.sh"), studies, out, "https://h:4433/", "ab"],
                                  check=True, capture_output=True, text=True)
            for sid in ["a.1", "x" * 23]:
                with self.subTest(skipped=sid):
                    self.assertIn(f"series-root: {sid} skipped", root.stderr)
                    self.assertFalse((out / sid).exists())
            # An id is ASCII wherever it is read: a non-ASCII name the script would never write is still not served.
            (out / "é").mkdir(exist_ok=True)
            (out / "é/metadata.json").write_text("{}")
            dev_server.Handler.series_dir = out.resolve()
            try:
                self.assertEqual(self.get("/")[2], b"<p>list", "a host of several series opens on their list")
                self.assertEqual(self.get("/?series=a1")[2], b"<p>viewer")
                self.assertEqual(self.get("/list")[0], 404, "the list has one address")
                self.assertEqual(self.get("/series/index.json")[2], b'["a1", "b-2"]\n')
                self.assertEqual(self.get("/series/b-2/metadata")[2], b'{"frameCount": 5}')
                self.assertEqual(self.get("/wt/a1/dev-transport.json")[2],
                                 b'{"wt_url": "https://h:4433/id/6131", "cert_sha256": "ab", "client": "ts"}\n')
                for path in ["/series/lone/metadata", "/series/../metadata", "/series/a.1/metadata", "/wt/zz/dev-transport.json", "/series/%C3%A9/metadata",
                             "/target/several/root/id/6131.sbnd"]:
                    with self.subTest(path=path):
                        self.assertEqual(self.get(path)[0], 404)
                self.assertTrue((out / "root/id/622d32.sbnd").resolve().samefile(studies / "b-2.sbnd"))
            finally:
                dev_server.Handler.series_dir = None

    def test_a_catalog_and_a_page_are_revalidated(self):
        """Metadata and pages carry `no-cache` beside their validator; a module keeps heuristic caching."""
        for path, want in [("/series/metadata", "no-cache"), ("/client/page.html", "no-cache"), ("/client/module.js", None)]:
            with self.subTest(path=path):
                _, headers, _ = self.get(path)
                self.assertEqual(headers.get("Cache-Control"), want)
                self.assertIsNotNone(headers.get("Last-Modified"))

    def test_revalidate_marks_every_response(self):
        """With `--revalidate` every response carries `no-cache`, a module and an error too, so a browser never runs a
        module older than the tree served: docs/client/evidence/stale-client-code.md."""
        dev_server.Handler.revalidate = True
        try:
            for path in ["/client/module.js", "/client/page.html", "/series/metadata", "/nowhere.js"]:
                with self.subTest(path=path):
                    self.assertEqual(self.get(path)[1].get("Cache-Control"), "no-cache")
        finally:
            dev_server.Handler.revalidate = False

    def test_the_viewer_alone_carries_the_policy(self):
        """The viewer's page runs no inline script and connects on loopback alone, WebSocket included; a lab page is left without a policy."""
        for path in ["/", "/client/viewer/index.html?wt=x"]:
            with self.subTest(path=path):
                csp = self.get(path)[1].get("Content-Security-Policy", "")
                self.assertIn("script-src 'self' 'unsafe-eval';", csp)
                self.assertIn("connect-src 'self' http://127.0.0.1:* https://127.0.0.1:* wss://127.0.0.1:*;", csp)
        self.assertIsNone(self.get("/lab/bench.html")[1].get("Content-Security-Policy"))

    def test_the_policy_connects_to_the_bound_address_too(self):
        """A page bound to a laptop's address may dial its servers there, and on loopback still."""
        self.assertIn("connect-src 'self' http://127.0.0.1:* https://127.0.0.1:* wss://127.0.0.1:* http://10.9.0.1:* https://10.9.0.1:* wss://10.9.0.1:*;",
                      dev_server.policy("10.9.0.1"))
        self.assertEqual(dev_server.policy("127.0.0.1"), dev_server.Handler.csp)


COMMAND = [sys.executable, str(Path(__file__).with_name("dev-server.py")), "--port", "0", "--transport", "/dev/null"]


@contextmanager
def started(*args):
    """dev-server.py on a free port; yields the URL it prints."""
    p = subprocess.Popen([*COMMAND, *args], stdout=subprocess.PIPE, text=True)
    try:
        yield p.stdout.readline().split()[1]
    finally:
        p.kill()
        p.wait()


class Binding(unittest.TestCase):
    def get(self, url):
        with urllib.request.urlopen(url, timeout=5) as r:
            return r.status, r.headers.get("Content-Security-Policy", "")

    def test_loopback_alone_by_default(self):
        """With no --bind, the page answers on 127.0.0.1 and on no other address of the host."""
        with started() as url:
            self.assertTrue(url.startswith("http://127.0.0.1:"), url)
            self.assertEqual(self.get(url)[0], 200)
            with self.assertRaises(urllib.error.URLError):
                self.get(url.replace("127.0.0.1", "127.0.0.2"))

    def test_bind_serves_that_address_alone_with_its_policy(self):
        """--bind ADDR serves the page at ADDR alone, and its policy connects there."""
        with started("--bind", "127.0.0.2") as url:
            self.assertTrue(url.startswith("http://127.0.0.2:"), url)
            status, csp = self.get(url)
            self.assertEqual(status, 200)
            self.assertIn("https://127.0.0.2:* wss://127.0.0.2:*;", csp)
            with self.assertRaises(urllib.error.URLError):
                self.get(url.replace("127.0.0.2", "127.0.0.1"))

    def test_bind_refuses_every_address(self):
        """--bind 0.0.0.0 would serve the page to every network the laptop is on: refused, by name."""
        run = subprocess.run([*COMMAND, "--bind", "0.0.0.0"], capture_output=True, text=True, timeout=10)
        self.assertEqual(run.returncode, 2)
        self.assertIn("one address", run.stderr)

    def test_cert_serves_https_alone(self):
        """--cert and --key serve the page over TLS with that certificate; plain http on the port gets no page, and a
        connection that never speaks does not hold the next one."""
        with tempfile.TemporaryDirectory() as d:
            cert, key = Path(d, "cert.pem"), Path(d, "key.pem")
            subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-nodes",
                            "-keyout", key, "-out", cert, "-days", "1", "-subj", "/CN=127.0.0.1", "-addext", "subjectAltName=IP:127.0.0.1"],
                           check=True, capture_output=True)
            with started("--cert", str(cert), "--key", str(key)) as url:
                self.assertTrue(url.startswith("https://127.0.0.1:"), url)
                trusted = ssl.create_default_context(cafile=cert)
                with urllib.request.urlopen(url, timeout=5, context=trusted) as r:
                    self.assertEqual(r.status, 200)
                    self.assertEqual(r.headers["Cross-Origin-Opener-Policy"], "same-origin")
                with self.assertRaises((urllib.error.URLError, ConnectionError)):
                    urllib.request.urlopen(url.replace("https:", "http:"), timeout=5)
                host, port = url.split("//")[1].rstrip("/").split(":")
                with socket.create_connection((host, int(port))):
                    with urllib.request.urlopen(url, timeout=5, context=trusted) as r:
                        self.assertEqual(r.status, 200, "a silent connection held the next one")

    def test_cert_without_key_refused(self):
        """--cert alone, or --key alone, is refused before anything is served."""
        for flag in ("--cert", "--key"):
            run = subprocess.run([*COMMAND, flag, "/dev/null"], capture_output=True, text=True, timeout=10)
            self.assertEqual(run.returncode, 2)
            self.assertIn("go together", run.stderr)


if __name__ == "__main__":
    unittest.main()
