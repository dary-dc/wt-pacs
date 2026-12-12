#!/usr/bin/env python3
"""The published deploy's `server` and `web` recreated at every block's start with `tcp_slow_start_after_idle` as deployed
(0) or at 1, in the order 0, 1, 1, 0, ..., each container's value read back at the block's start and end into switch.log,
while h3.py serves arm S and, if named, a link profile holds the host's egress. Everything is put back at the end, whatever
happened. claude/tcp-idle-adopt:docs/transport/evidence/tcp-restart-after-idle.md §2

  idle-deploys.sh block_s=<s> blocks=<n> [profile=<name>] <series>...
"""
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEY = "net.ipv4.tcp_slow_start_after_idle"
PROC = "/proc/sys/net/ipv4/tcp_slow_start_after_idle"
SWITCHED = ("server", "web")
CYCLE = ("0", "1", "1", "0")
PROFILE = re.compile(r"[a-z0-9-]{1,24}")
SERIES = re.compile(r"[A-Za-z0-9_-]{1,22}")
MAX_SERVE_S = 3000
HELPER = ["sudo", "-n", "/usr/local/sbin/wt-pacs-egress-profile"]


def parsed(args):
    """(block_s, blocks, profile or None, [series]), or a ValueError naming the bad word."""
    block_s = blocks = profile = None
    series = []
    for word in args:
        key, _, value = word.partition("=")
        if key in ("block_s", "blocks") and value.isdigit() and int(value) > 0:
            block_s, blocks = (int(value), blocks) if key == "block_s" else (block_s, int(value))
        elif key == "profile" and PROFILE.fullmatch(value):
            profile = value
        elif SERIES.fullmatch(word):
            series.append(word)
        else:
            raise ValueError(f"{word}: block_s=<s> blocks=<n> [profile=<name>] <series>...")
    if not (block_s and blocks and series):
        raise ValueError("block_s=<s> blocks=<n> and at least one series")
    if block_s * blocks + 120 > MAX_SERVE_S:
        raise ValueError(f"block_s x blocks + 120 s must fit h3.py's {MAX_SERVE_S} s")
    return block_s, blocks, profile, series


def setting(block):
    return CYCLE[block % len(CYCLE)]


def override(value):
    """The compose override that recreates the switched services at `value`; None keeps the deployed compose."""
    return None if value == "0" else {"services": {s: {"sysctls": {KEY: value}} for s in SWITCHED}}


def log_line(at_ms, mark, value, read):
    return f"{at_ms},{mark},{value}," + " ".join(f"{k}={v}" for k, v in read.items())


def held(line):
    """Whether every switched container read back the line's setting (the host is read, never switched)."""
    _, _, value, values = line.split(",", 3)
    read = dict(part.split("=") for part in values.split())
    return all(read.get(s) == value for s in SWITCHED)


def now_ms():
    return int(time.time() * 1000)


class Deploy:
    """The published deploy as lab/host/deploy.sh started it."""

    def __init__(self, src, name):
        self.compose = ["docker", "compose", "-p", "wt-pacs", "-f", str(Path(src, "deploy/compose.yml"))]
        self.env = {**os.environ, "WS_URL": f"wss://{name}/"}  # deploy.sh's published form
        config = json.loads(self.run("config", "--format", "json"))
        modes = {s: config["services"][s].get("network_mode") for s in SWITCHED}
        if any(m == "host" for m in modes.values()) or "host" in docker("inspect", "-f", "{{.HostConfig.NetworkMode}}", "wt-pacs-server-1"):
            raise RuntimeError("a host-network deploy: deploy.sh <commit> published first")
        if any(config["services"][s].get("sysctls", {}).get(KEY) != "0" for s in SWITCHED):
            raise RuntimeError(f"the deployed compose does not set {KEY} 0: deploy claude/tcp-idle-adopt first")

    def run(self, *args, extra=()):
        return subprocess.run([*self.compose, *extra, *args], check=True, capture_output=True, text=True, env=self.env).stdout

    def serve(self, value, scratch):
        extra = ()
        if override(value):
            path = Path(scratch, "idle.json")
            path.write_text(json.dumps(override(value)))
            extra = ("-f", str(path))
        self.run("up", "-d", "--wait", "--no-build", "--force-recreate", *SWITCHED, extra=extra)


def docker(*args):
    return subprocess.run(["docker", *args], capture_output=True, text=True).stdout.strip()


def read_back():
    """The value in each switched container's namespace (`absent` if it cannot be read), and the host's."""
    read = {}
    for s in SWITCHED:
        v = docker("run", "--rm", "--network", f"container:wt-pacs-{s}-1", "--entrypoint", "cat", "wt-pacs-web", PROC)
        read[s] = v if v in ("0", "1") else "absent"
    read["host"] = Path(PROC).read_text().strip()
    return read


def main(args):
    try:
        block_s, blocks, profile, series = parsed(args)
    except ValueError as e:
        print(f"idle-deploys.sh: {e}")
        return 2
    results = Path(os.environ["RESULTS"])
    deploy = Deploy(os.environ["LAB_SRC"], os.environ["LAB_NAME"])
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    serve_s = block_s * blocks + 120
    with open(results / "h3.out", "w") as h3_out, open(results / "switch.log", "a") as log, tempfile.TemporaryDirectory() as scratch:
        s_arm = subprocess.Popen([sys.executable, str(HERE / "h3.py"), str(serve_s), *series], stdout=h3_out, stderr=subprocess.STDOUT)
        try:
            if profile:
                subprocess.run([*HELPER, "apply", profile, str(serve_s + 60)], check=True)
                print(f"profile {profile} applied {now_ms()}", flush=True)
            for k in range(blocks):
                v = setting(k)
                deploy.serve(v, scratch)
                log.write(log_line(now_ms(), k, v, read_back()) + "\n")
                log.flush()
                time.sleep(block_s)
                line = log_line(now_ms(), f"{k}-read", v, read_back())
                log.write(line + "\n")
                log.flush()
                print(f"block {k} at {v}: {'held' if held(line) else 'NOT HELD'}", flush=True)
        finally:
            deploy.serve("0", scratch)
            log.write(log_line(now_ms(), "end", "0", read_back()) + "\n")
            if profile:
                subprocess.run([*HELPER, "show"], stdout=open(results / "qdisc.txt", "w"), check=False)
                subprocess.run([*HELPER, "clear"], check=False)
            s_arm.terminate()
            s_arm.wait(timeout=60)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
