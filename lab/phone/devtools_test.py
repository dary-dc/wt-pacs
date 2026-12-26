#!/usr/bin/env python3
"""devtools.py against a stand-in DevTools endpoint on loopback: the WebSocket handshake and framing, and the CDP
calls each command makes."""
import base64
import hashlib
import http.server
import io
import json
import os
import shutil
import socket
import subprocess
import tempfile
import struct
import sys
import threading
import time
import unittest
import urllib.error
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import devtools  # noqa: E402


TIMEOUT = 5


def page_of(url):
    return devtools.Page(url, TIMEOUT)


def read_frame(conn: socket.socket) -> tuple:
    def exact(n):
        out = b""
        while len(out) < n:
            chunk = conn.recv(n - len(out))
            if not chunk:
                raise EOFError
            out += chunk
        return out
    b0, b1 = exact(2)
    n = b1 & 0x7F
    if n == 126:
        n = struct.unpack("!H", exact(2))[0]
    elif n == 127:
        n = struct.unpack("!Q", exact(8))[0]
    mask = exact(4) if b1 & 0x80 else b""
    payload = exact(n)
    return b0, bool(mask), bytes(b ^ mask[i % 4] for i, b in enumerate(payload)) if mask else payload


def server_frame(payload: bytes, opcode: int = 1, fin: bool = True) -> bytes:
    n = len(payload)
    head = bytes([(0x80 if fin else 0) | opcode])
    if n < 126:
        head += bytes([n])
    elif n < 1 << 16:
        head += bytes([126]) + struct.pack("!H", n)
    else:
        head += bytes([127]) + struct.pack("!Q", n)
    return head + payload


class StandIn:
    """One WebSocket client at a time; `handle(conn, message)` answers each CDP call."""

    def __init__(self, handle, accept_suffix=""):
        self.handle, self.accept_suffix = handle, accept_suffix
        self.listener = socket.create_server(("127.0.0.1", 0))
        self.url = f"ws://127.0.0.1:{self.listener.getsockname()[1]}/devtools/page/X"
        self.received = []
        threading.Thread(target=self._serve, daemon=True).start()

    def _serve(self):
        conn, _ = self.listener.accept()
        head = b""
        while b"\r\n\r\n" not in head:
            head += conn.recv(4096)
        key = next(line.split(":", 1)[1].strip() for line in head.decode().split("\r\n")
                   if line.lower().startswith("sec-websocket-key"))
        accept = base64.b64encode(hashlib.sha1((key + devtools.WEBSOCKET_GUID).encode()).digest()).decode()
        conn.sendall(f"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                     f"Sec-WebSocket-Accept: {accept}{self.accept_suffix}\r\n\r\n".encode())
        try:
            while True:
                b0, masked, payload = read_frame(conn)
                self.received.append((b0, masked, payload))
                if b0 & 0x0F == 1:
                    self.handle(conn, json.loads(payload))
        except (EOFError, OSError):
            pass


def reply(conn, message, result):
    conn.sendall(server_frame(json.dumps({"id": message["id"], "result": result}).encode()))


def event(conn, method, params):
    conn.sendall(server_frame(json.dumps({"method": method, "params": params}).encode()))


class Framing(unittest.TestCase):
    def test_a_client_frame_is_masked_and_carries_any_length(self):
        """Every client frame is masked (RFC 6455 §5.3), and lengths across the 7-bit, 16-bit and 64-bit
        encodings arrive whole, so a trace chunk or a long evaluation is not cut."""
        a, b = socket.socketpair()
        b.settimeout(TIMEOUT)
        for n in (0, 125, 126, 65535, 65536, 200000):
            payload = bytes(i % 251 for i in range(n))
            a.sendall(devtools.encode_frame(payload))
            b0, masked, got = read_frame(b)
            self.assertEqual((b0, masked, got), (0x81, True, payload), n)

    def test_a_wrong_accept_key_refuses_the_connection(self):
        """A server that does not answer the handshake's key is not DevTools: the client refuses it."""
        stand_in = StandIn(lambda conn, m: None, accept_suffix="x")
        with self.assertRaises(ConnectionError):
            devtools.WebSocket(stand_in.url, TIMEOUT)

    def test_fragments_and_pings_on_the_way_to_a_reply(self):
        """A reply split in fragments is joined, and a ping met on the way is answered with a pong."""
        def handle(conn, m):
            body = json.dumps({"id": m["id"], "result": {"value": "joined"}}).encode()
            conn.sendall(server_frame(b"hi", opcode=9) + server_frame(body[:5], fin=False)
                         + server_frame(body[5:], opcode=0))
        stand_in = StandIn(handle)
        page = page_of(stand_in.url)
        self.assertEqual(page.call("Anything"), {"value": "joined"})
        time.sleep(0.1)
        self.assertIn((0x8A, True, b"hi"), stand_in.received)


class Commands(unittest.TestCase):
    def test_an_event_before_the_reply_is_kept_for_later(self):
        """An event arriving before a call's reply is not lost: the next read returns it."""
        def handle(conn, m):
            event(conn, "Runtime.consoleAPICalled", {"type": "error", "args": [{"value": "boom"}]})
            reply(conn, m, {})
        page = page_of(StandIn(handle).url)
        page.call("Runtime.enable")
        self.assertEqual(page.next_event(time.monotonic() + 1)["method"], "Runtime.consoleAPICalled")

    def test_console_prints_calls_exceptions_and_log_entries(self):
        """`console` enables Runtime and Log and prints one JSON line per console call, exception and log entry."""
        calls = []

        def handle(conn, m):
            calls.append(m["method"])
            reply(conn, m, {})
            if m["method"] == "Log.enable":
                event(conn, "Runtime.consoleAPICalled", {"type": "error", "args": [{"value": "lossless failed"}]})
                event(conn, "Runtime.exceptionThrown", {"exceptionDetails": {"exception": {"description": "E"}}})
                event(conn, "Log.entryAdded", {"entry": {"level": "warning", "text": "w", "source": "network"}})
                event(conn, "Page.frameNavigated", {})
        out = io.StringIO()
        devtools.console(page_of(StandIn(handle).url), 0.5, out)
        lines = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual(calls, ["Runtime.enable", "Log.enable"])
        self.assertEqual([(x["kind"], x["text"]) for x in lines],
                         [("error", "lossless failed"), ("exception", "E"), ("warning", "w")])

    def test_eval_returns_the_value_and_raises_on_an_exception(self):
        """`eval` asks for the value itself, awaits a promise, and turns a page exception into an error."""
        def handle(conn, m):
            p = m["params"]
            if p["expression"] == "bad":
                reply(conn, m, {"result": {}, "exceptionDetails": {"text": "Uncaught"}})
            else:
                self.assertTrue(p["returnByValue"] and p["awaitPromise"])
                reply(conn, m, {"result": {"value": [1, 2]}})
        page = page_of(StandIn(handle).url)
        self.assertEqual(devtools.evaluate(page, "ok"), [1, 2])
        with self.assertRaises(RuntimeError):
            devtools.evaluate(page, "bad")

    def test_trace_writes_the_whole_stream(self):
        """`trace` starts tracing to a stream, ends it, and writes every chunk to the file, base64 or not."""
        chunks = [{"data": base64.b64encode(b'{"traceEvents":[').decode(), "base64Encoded": True},
                  {"data": "1,2]}", "eof": True}]

        def handle(conn, m):
            if m["method"] == "Tracing.end":
                reply(conn, m, {})
                event(conn, "Tracing.tracingComplete", {"stream": "s1"})
            elif m["method"] == "IO.read":
                self.assertEqual(m["params"]["handle"], "s1")
                reply(conn, m, chunks.pop(0))
            else:
                if m["method"] == "Tracing.start":
                    self.assertEqual(m["params"]["transferMode"], "ReturnAsStream")
                reply(conn, m, {})
        out = Path(self.tmp) / "trace.json"
        n = devtools.trace(page_of(StandIn(handle).url), str(out), 0.1)
        self.assertEqual(out.read_bytes(), b'{"traceEvents":[1,2]}')
        self.assertEqual(n, len(out.read_bytes()))

    def setUp(self):
        import tempfile
        self.tmp = tempfile.mkdtemp()


class OpenTab(unittest.TestCase):
    URL = "http://localhost:8792/p.html?a=1&b=2"

    def stand_in(self, intents):
        url = self.URL

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def send(self, code, body):
                self.send_response(code)
                self.end_headers()
                self.wfile.write(json.dumps(body).encode())

            def do_PUT(self):
                self.send(500, "Could not create new page")

            def do_GET(self):
                if self.path == "/json/version":
                    self.send(200, {"Android-Package": "org.chromium.chrome"})
                else:
                    self.send(200, [{"type": "page", "url": "about:blank", "id": "B"}] + (
                        [{"type": "page", "url": url, "id": "T"}] if intents else []))
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        return server.server_address[1]

    def test_a_refused_new_tab_is_opened_by_an_intent_to_the_browser_devtools_names(self):
        """When DevTools refuses a new tab, the URL goes by a VIEW intent to the package DevTools reports, quoted for
        the device's shell, and the tab returned is the one at that URL."""
        intents = []
        port = self.stand_in(intents)
        with mock.patch.object(devtools.subprocess, "run", lambda args, **_: intents.append(args)):
            tab = devtools.open_tab(port, self.URL, "adb")
        self.assertEqual(tab["id"], "T")
        self.assertEqual(intents[0][:2], ["adb", "shell"])
        self.assertIn(f"-d '{self.URL}'", intents[0][2])
        self.assertIn("-n org.chromium.chrome/", intents[0][2])

    def test_without_adb_a_refused_new_tab_raises(self):
        """Without adb the refusal is the caller's: nothing is sent to the device."""
        port = self.stand_in([])
        with self.assertRaises(urllib.error.HTTPError):
            devtools.open_tab(port, self.URL)


FAKE_ADB = f"""#!{sys.executable}
import json, os, sys
here = os.path.dirname(sys.argv[0])
device = json.load(open(os.path.join(here, "device.json")))
with open(os.path.join(here, "argv"), "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
args = sys.argv[1:]
if args[:2] == ["shell", "pidof"]:
    print(device["pids"].get(args[2], ""))
elif args[:1] == ["shell"] and "getprop" in args[1]:
    print(device["qemu"])
elif args[:2] == ["forward", "--remove"]:
    os.remove(os.path.join(here, "forwarded"))
elif args[:1] == ["forward"]:
    open(os.path.join(here, "forwarded"), "w").write(args[2].removeprefix("localabstract:"))
"""


class Device:
    """A fake adb and the DevTools endpoint behind its forward: each abstract socket answers as its browser, a name
    nobody holds closes the connection as adb's forward does."""

    def __init__(self, test, sockets, pids, qemu="0"):
        self.dir = tempfile.mkdtemp()
        test.addCleanup(shutil.rmtree, self.dir)
        with open(os.path.join(self.dir, "device.json"), "w") as f:
            json.dump({"sockets": sockets, "pids": pids, "qemu": qemu}, f)
        self.adb = os.path.join(self.dir, "adb")
        with open(self.adb, "w") as f:
            f.write(FAKE_ADB)
        os.chmod(self.adb, 0o755)
        here = self.dir

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                try:
                    package = sockets.get(open(os.path.join(here, "forwarded")).read())
                except FileNotFoundError:
                    package = None
                if package is None:
                    self.close_connection = True
                    return
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({"Android-Package": package}).encode())
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        test.addCleanup(server.shutdown)
        self.port = server.server_address[1]

    def calls(self):
        with open(os.path.join(self.dir, "argv")) as f:
            return [json.loads(line) for line in f]


STABLE, BETA = "com.android.chrome", "com.chrome.beta"


class Forward(unittest.TestCase):
    def test_two_channels_in_either_order_each_gets_its_own_socket(self):
        """Whichever channel started first holds the plain name; asked for either, the forward ends on the socket that
        answers as that package, never on the other channel's."""
        for first, second in ((STABLE, BETA), (BETA, STABLE)):
            sockets = {"chrome_devtools_remote": first, "chrome_devtools_remote_222": second}
            d = Device(self, sockets, {first: "111", second: "222"})
            for package in (first, second):
                name = devtools.forward([d.adb], d.port, package, within_s=0)
                self.assertEqual(sockets[name], package)
                self.assertEqual(devtools.answering_package(d.port), package)

    def test_no_socket_of_the_named_browser_stops_and_leaves_nothing_forwarded(self):
        """Only the person's own Chrome running: asked for the channel under test, it stops rather than attach to it."""
        d = Device(self, {"chrome_devtools_remote": STABLE}, {STABLE: "111"})
        with self.assertRaises(SystemExit) as stop:
            devtools.forward([d.adb], d.port, BETA, within_s=0)
        self.assertIn(BETA, str(stop.exception))
        self.assertEqual(d.calls()[-1], ["forward", "--remove", f"tcp:{d.port}"])
        self.assertIsNone(devtools.answering_package(d.port))

    def test_a_phone_has_no_default_browser_and_an_emulator_has_its_chrome(self):
        """With no package named a phone stops before any forward; an emulator takes its own Chrome; a named package is
        taken as named."""
        phone = Device(self, {"chrome_devtools_remote": STABLE}, {STABLE: "111"})
        with self.assertRaises(SystemExit):
            devtools.forward([phone.adb], phone.port, None, within_s=0)
        self.assertFalse(any(c[0] == "forward" for c in phone.calls()))
        emulator = Device(self, {"chrome_devtools_remote": STABLE}, {STABLE: "111"}, qemu="1")
        self.assertEqual(devtools.browser_package([emulator.adb], None), STABLE)
        self.assertEqual(devtools.browser_package([phone.adb], BETA), BETA)

    def test_the_command_line_forwards_to_the_named_browser_and_refuses_an_unnamed_one_on_a_phone(self):
        """The shell scripts' form: `forward` exits 0 on the named browser's socket; `package` with none named fails."""
        d = Device(self, {"chrome_devtools_remote": STABLE, "chrome_devtools_remote_222": BETA}, {STABLE: "111", BETA: "222"})
        script = str(Path(devtools.__file__))
        ok = subprocess.run([sys.executable, "-I", script, "--adb", d.adb, "--port", str(d.port), "--package", BETA, "forward"])
        self.assertEqual(ok.returncode, 0)
        self.assertEqual(devtools.answering_package(d.port), BETA)
        refused = subprocess.run([sys.executable, "-I", script, "--adb", d.adb, "package"], capture_output=True, text=True)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("name the browser under test", refused.stderr)


if __name__ == "__main__":
    unittest.main()
