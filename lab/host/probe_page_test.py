#!/usr/bin/env python3
"""lab/host/probe-page.sh: the probe's page is served on TCP 4434 under the deploy's pair and stops at its time; a kill of the
job's process group frees 4434 and leaves nothing running; a taken 4434 is refused before the key is read; the deploy is only
ever asked to `run --rm`, so nothing of it is stopped. `docker` and `ss` are stubbed: no host is touched."""
import os
import signal
import socket
import ssl
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "probe-page.sh"
PORT = 4434

DOCKER = """#!/usr/bin/env bash
echo "$*" >> "$CALLS"
tls=$(printf '%s\\n' "$@" | sed -n 's/:\\/tls:ro$//p')
exec cat "$tls/$(basename "${@: -1}")"
"""
SS = """#!/usr/bin/env bash
[ -n "${SS_TAKEN:-}" ] && echo "LISTEN 0 4096 0.0.0.0:4434 0.0.0.0:*"
exit 0
"""


def fixture(d):
    """A stub `docker` and `ss` first on PATH, a self-signed pair in TLS_DIR, LAB_SRC's deploy/.env naming it."""
    d = Path(d)
    bin_, tls, src, results = d / "bin", d / "tls", d / "src", d / "results"
    for p in (bin_, tls, src / "deploy", results):
        p.mkdir(parents=True)
    for name, body in (("docker", DOCKER), ("ss", SS)):
        (bin_ / name).write_text(body)
        (bin_ / name).chmod(0o755)
    subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-days", "1",
                    "-subj", "/CN=localhost", "-keyout", tls / "key.pem", "-out", tls / "cert.pem"], check=True, capture_output=True)
    (src / "deploy/.env").write_text(f"DOMAIN=localhost\nTLS_DIR={tls}\n")
    return {**os.environ, "PATH": f"{bin_}:{os.environ['PATH']}", "LAB_SRC": str(src), "CALLS": str(results / "calls"),
            "RESULTS": str(results)}


def start(env, seconds):
    return subprocess.Popen(["bash", SCRIPT, str(seconds)], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, start_new_session=True)


def until_serving(job):
    seen = ""
    for line in job.stdout:
        seen += line
        if "/coop/index.html" in line:
            return seen
    raise AssertionError(f"never served, exit {job.wait()}")


def fetch(path):
    insecure = ssl.create_default_context()
    insecure.check_hostname, insecure.verify_mode = False, ssl.CERT_NONE
    with urllib.request.urlopen(f"https://127.0.0.1:{PORT}{path}", context=insecure, timeout=5) as r:
        return r.status, r.headers


def port_free():
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("0.0.0.0", PORT))
            return True
        except OSError:
            return False


def deploy_untouched(env):
    calls = Path(env["CALLS"]).read_text().splitlines()
    assert len(calls) == 2 and all(c.startswith("run --rm ") for c in calls), calls


def test_served_then_stopped():
    """The page answers with the probe's headers under the deploy's pair, and the job ends by itself at its time, 4434 free;
    its output names no TLS_DIR path and it leaves nothing in $RESULTS but the stubs' log."""
    with tempfile.TemporaryDirectory() as d:
        env = fixture(d)
        job = start(env, 3)
        out = until_serving(job)
        status, headers = fetch("/dip/index.html")
        assert status == 200 and headers["Document-Isolation-Policy"] == "isolate-and-require-corp", headers
        assert job.wait(timeout=10) == 0
        out += job.stdout.read()
        assert "ended " in out and str(Path(d) / "tls") not in out, out
        assert os.listdir(env["RESULTS"]) == ["calls"], os.listdir(env["RESULTS"])
        assert port_free()
        deploy_untouched(env)


def test_frame_bounded():
    """`/frame/<bytes>` answers the page's 262 144 and refuses with 404 a size past its bound, allocating nothing."""
    with tempfile.TemporaryDirectory() as d:
        job = start(fixture(d), 3)
        until_serving(job)
        assert fetch("/frame/262144")[0] == 200
        try:
            fetch("/frame/400000000")
            raise AssertionError("a 400 MB frame was served")
        except urllib.error.HTTPError as e:
            assert e.code == 404, e
        job.wait(timeout=10)


def test_silent_peer_holds_only_itself():
    """With a TCP peer connected and silent, a page is fetched within a second and the job still ends within a second of
    its time."""
    with tempfile.TemporaryDirectory() as d:
        job = start(fixture(d), 3)
        until_serving(job)
        serving = time.monotonic()
        with socket.create_connection(("127.0.0.1", PORT)):
            t = time.monotonic()
            assert fetch("/coop/index.html")[0] == 200
            assert time.monotonic() - t < 1, time.monotonic() - t
            job.wait(timeout=10)
            assert time.monotonic() - serving < 3 + 1, time.monotonic() - serving


def test_killed_leaves_nothing():
    """SIGTERM to the job's group, as the runner's timeout sends it, ends every process of it and frees 4434."""
    with tempfile.TemporaryDirectory() as d:
        env = fixture(d)
        job = start(env, 600)
        until_serving(job)
        os.killpg(job.pid, signal.SIGTERM)
        job.wait(timeout=10)
        for _ in range(50):
            try:
                os.killpg(job.pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.1)
        else:
            raise AssertionError("a process of the job outlived its group's SIGTERM")
        assert port_free()
        deploy_untouched(env)


def test_taken_port_refused():
    """With 4434 listed as taken, the job exits 3 and reads no certificate; bad seconds exit 2."""
    with tempfile.TemporaryDirectory() as d:
        env = {**fixture(d), "SS_TAKEN": "1"}
        r = subprocess.run(["bash", SCRIPT, "5"], env=env, capture_output=True, text=True)
        assert r.returncode == 3 and "4434 is taken" in r.stdout, r
        assert not Path(env["CALLS"]).exists()
        for bad in ("0", "3001", "ten", ""):
            assert subprocess.run(["bash", SCRIPT, bad], env=env, capture_output=True).returncode != 0, bad


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print(f"ok {name}")
