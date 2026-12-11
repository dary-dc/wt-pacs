#!/usr/bin/env python3
"""Arm H beside S and W: S's nginx on 4434 (HTTP/3 on UDP, HTTP/2 on TCP) for the whole job, and in each link profile's
segment the controller blocks switched on the host's clock, a switch log of when each served, H's sockets sampled; the
profile, the route and W's flags put back at the end, whatever happened. docs/transport/delivery-prior-art.md §8.1.1.

  h2.sh warm_s=<s> <profile>=<slot_s>... <series>...    a profile of lab/host/egress-profile, or none
"""
import json
import os
import re
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h3  # noqa: E402
from arms import Deploy  # noqa: E402

PROFILES = ("none", "clean-40", "loss1-40", "loss3-40", "far-40", "burst1-40", "policer-10", "deep-18")
W_FLAGS = {"cubic": ["--congestion", "cubic-restart"], "bbr": ["--congestion", "bbr"], "stock": ["--congestion", "cubic-restart"]}  # named: the release defaults to bbr
SWITCH_S = 60  # a block's allowance for recreating W's servers, in the job's budget
MAX_S = 3300  # under the runner's 3 600 s timeout and its 30 s kill
SAMPLE_S = 1.0  # seconds; at 0.2 the samples alone passed $RESULTS' 1 MiB (H2-ARM-RUN's first job)
LOG_FORMAT = """log_format h3 '$msec $server_protocol $status $body_bytes_sent $request_time "$request_method $request_uri" "$http_range"';"""
LOG_FORMAT_H2 = """log_format h3 '$msec $remote_addr $server_protocol $ssl_protocol $status $body_bytes_sent $request_time "$request_method $request_uri"';"""
STOCK_LINES = ("    http3_stream_buffer_size 4m;\n", "    quic_gso on;\n")
IPV4 = re.compile(r"(?:\d{1,3}\.){3}\d{1,3}")


def parsed(args):
    """(warm_s, [(profile, slot_s)], [series]), or a ValueError naming the bad word."""
    warm_s, segments, series = None, [], []
    for word in args:
        key, eq, value = word.partition("=")
        if key == "warm_s" and value.isdigit() and int(value) > 0:
            warm_s = int(value)
        elif eq and key in PROFILES and value.isdigit() and int(value) > 0:
            segments.append((key, int(value)))
        elif not eq and h3.SERIES.fullmatch(word):
            series.append(word)
        else:
            raise ValueError(f"{word}: warm_s=<s>, <profile>=<slot_s> ({', '.join(PROFILES)}) or a series")
    if not (warm_s and segments and series):
        raise ValueError("warm_s=<s>, one or more <profile>=<slot_s> and one or more series")
    if planned_s(warm_s, segments) > MAX_S:
        raise ValueError(f"{planned_s(warm_s, segments)} s planned, over {MAX_S}")
    return warm_s, segments, series


def blocks(profile):
    """The segment's blocks in order: cubic, bbr, bbr, cubic; in clean-40 the two stock blocks in the middle."""
    return ["cubic", "bbr", "stock", "stock", "bbr", "cubic"] if profile == "clean-40" else ["cubic", "bbr", "bbr", "cubic"]


def planned_s(warm_s, segments):
    return sum(warm_s + len(blocks(p)) * (slot_s + SWITCH_S) for p, slot_s in segments)


def config(stock):
    """S's config with each request's peer and TLS version logged (SC1); stock without the two tuned lines (S-stock)."""
    text = h3.CONFIG.replace(LOG_FORMAT, LOG_FORMAT_H2)
    for line in STOCK_LINES if stock else ():
        text = text.replace(line, "")
    return text


def peers(log, since_ms):
    """The peer address of each request logged at or after `since_ms`."""
    found = set()
    for line in log.read_text().splitlines() if log.exists() else []:
        at, _, rest = line.partition(" ")
        if float(at) * 1000 >= since_ms:
            found.add(rest.split(" ", 1)[0])
    return found


def sockets(text, runner):
    """`ss -Htin`'s established sockets on 4434 as {peer, cc, rtt_ms, minrtt_ms}, the peer only "runner" or "other"."""
    rows, lines = [], text.splitlines()
    for head, info in zip(lines, lines[1:]):
        if head[:1].isspace() or not info[:1].isspace():
            continue
        peer = head.split()[3].rsplit(":", 1)[0].strip("[]").removeprefix("::ffff:")
        cc = re.search(r"\b(cubic|bbr|reno)\b", info)
        rtt, minrtt = re.search(r"\brtt:([\d.]+)", info), re.search(r"\bminrtt:([\d.]+)", info)
        rows.append({"peer": "runner" if peer == runner else "other", "cc": cc and cc.group(1),
                     "rtt_ms": rtt and float(rtt.group(1)), "minrtt_ms": minrtt and float(minrtt.group(1))})
    return rows


def sample(stop, out, host):
    """The runner's H sockets every SAMPLE_S into `out`, one line a sample that has any, until `stop` is set."""
    with open(out, "a") as f:
        while not stop.wait(SAMPLE_S):
            text = subprocess.run(["ss", "-Htin", "state", "established", "( sport = :4434 )"], capture_output=True, text=True).stdout
            mine = [s for s in sockets(text, host.runner) if s["peer"] == "runner"]
            if mine:
                f.write(json.dumps({"utc_ms": h3_ms(), "sockets": mine}) + "\n")


def first_flight(name, addr):
    """The bytes S's TLS 1.3 handshake sends before the client's Finished, read over TCP 4434: QUIC's first flight carries the
    same handshake messages, so it is the figure RFC 9000 §8.1's three-times limit is read against."""
    context = ssl.create_default_context()
    context.check_hostname, context.verify_mode = False, ssl.CERT_NONE
    context.minimum_version = ssl.TLSVersion.TLSv1_3
    incoming, outgoing = ssl.MemoryBIO(), ssl.MemoryBIO()
    tls = context.wrap_bio(incoming, outgoing, server_hostname=name)
    received = 0
    with socket.create_connection((addr, h3.PORT), timeout=10) as s:
        while True:
            try:
                tls.do_handshake()
                return received
            except ssl.SSLWantReadError:
                s.sendall(outgoing.read())
                data = s.recv(65536)
                if not data:
                    raise ConnectionError("closed during the handshake")
                received += len(data)
                incoming.write(data)


def h3_ms():
    return int(time.time() * 1000)


class Host:
    """The host's state a block sets: the egress profile, the runner's route and W's flags; `restore` puts each back."""

    def __init__(self, env, results, scratch, conf):
        self.helper = [env["EGRESS_PROFILE"]] if env.get("EGRESS_PROFILE") else ["sudo", "-n", "/usr/local/sbin/wt-pacs-egress-profile"]
        self.deploy, self.results, self.scratch, self.conf = Deploy(env["LAB_SRC"], False), results, scratch, conf
        self.runner = self.since = None

    def helper_run(self, *args):
        return subprocess.run([*self.helper, *args], check=True, capture_output=True, text=True).stdout

    def announce(self, segment, profile, kind):
        """What runs now, served as /h3/segment.json for the client to skip what this block does not run (K3)."""
        path = Path(self.conf).parent / "srv" / "h3" / "segment.json"
        path.write_text(json.dumps({"segment": segment, "profile": profile, "kind": kind}))
        path.chmod(0o644)

    def profile(self, name, deadline_s):
        if name != "none":
            self.helper_run("apply", name, str(deadline_s))

    def end_profile(self, segment, name):
        if name != "none":
            Path(self.results, f"seg-{segment}-{name}-qdisc.txt").write_text(self.helper_run("show").split("\n\n")[0])
            self.helper_run("clear")

    def block(self, kind, runner, deadline_s):
        """W's flags and H's route for `kind`; returns what W's server runs and which controllers the kernel offers."""
        self.helper_run("route-clear")
        if kind == "bbr":
            self.helper_run("route-bbr", runner, str(deadline_s))
        self.deploy.serve(W_FLAGS[kind], self.scratch)
        servers = h3.docker("ps", "-q", "--filter", "label=com.docker.compose.project=wt-pacs",
                            "--filter", "label=com.docker.compose.service=server").stdout.split()
        return {"w": [h3.docker("inspect", "-f", "{{.Config.Cmd}}", s).stdout.strip() for s in servers],
                "available": Path("/proc/sys/net/ipv4/tcp_available_congestion_control").read_text().strip()}

    def restore(self):
        for step in (lambda: self.helper_run("route-clear"), lambda: self.helper_run("clear"), lambda: self.deploy.serve([], self.scratch)):
            try:
                step()
            except Exception as e:  # each step is tried: one failing must not leave the others undone
                print(f"restore: {e!r}", flush=True)


def scrubbed(data, runner):
    """The access log's time, peer (runner or other: no address leaves the host), protocol, TLS version, status and bytes;
    the request is left out to keep $RESULTS under 1 MiB."""
    out = []
    for line in data.decode("utf-8", "replace").splitlines():
        at, _, rest = line.partition(" ")
        peer, _, tail = rest.partition(" ")
        out.append(" ".join([at, "runner" if peer == runner else "other", *tail.split()[:4]]))
    return ("\n".join(out) + "\n").encode()


def segment(host, i, profile, slot_s, warm_s, log, switches):
    """One profile's segment: the warm-up, then its blocks; the runner's address is read in the first warm-up, and a request
    from any other address since then stops the run (§8.1.1)."""
    host.profile(profile, warm_s + len(blocks(profile)) * (slot_s + SWITCH_S) + 120)
    host.since = host.since or h3_ms()
    host.announce(i, profile, "warm")
    time.sleep(warm_s)
    seen = peers(log, host.since)
    if host.runner is None and len(seen) == 1 and IPV4.fullmatch(next(iter(seen))):
        host.runner = next(iter(seen))
    if host.runner is None or seen != {host.runner}:
        raise RuntimeError(f"segment {i}: {len(seen)} peer addresses since the first warm-up (one IPv4 runner wanted)")
    for b, kind in enumerate(blocks(profile)):
        state = host.block(kind, host.runner, slot_s + SWITCH_S + 60)
        if kind == "stock" or b and blocks(profile)[b - 1] == "stock":
            h3.reload(host.conf, config(kind == "stock"))
        host.announce(i, profile, kind)
        start = h3_ms()
        time.sleep(slot_s)
        row = {"segment": i, "profile": profile, "block": b, "kind": kind, "start": start, "end": h3_ms(), **state}
        switches.write(json.dumps(row) + "\n")
        switches.flush()
        print(f"segment {i} {profile} block {b} {kind} {row['end'] - start} ms", flush=True)
    host.helper_run("route-clear")
    host.end_profile(i, profile)


def main(args, env=os.environ):
    try:
        warm_s, segments, series = parsed(args)
    except ValueError as e:
        print(f"h2.sh: {e}")
        return 2
    if h3.port_taken():
        print(f"h2.sh: {h3.PORT} is taken")
        return 3
    results = Path(env["RESULTS"])
    dev = subprocess.run(["ip", "-o", "route", "show", "default"], capture_output=True, text=True).stdout.split(" dev ")[1].split()[0]
    root = subprocess.run(["tc", "qdisc", "show", "dev", dev, "root"], capture_output=True, text=True).stdout.split()
    print(f"root qdisc {root[1] if len(root) > 1 else 'none'}")
    print(f"planned {planned_s(warm_s, segments)} s: {segments}", flush=True)
    stop, holder = threading.Event(), {}
    with tempfile.TemporaryDirectory() as scratch, \
            h3.nginx(series, env, config(False), lambda data: scrubbed(data, getattr(holder.get("host"), "runner", None))) as (conf, log):
        name, addr = env.get("LAB_NAME", "localhost"), env.get("LAB_PRIVATE_ADDR", "127.0.0.1")
        print(f"S first flight {first_flight(name, addr)} B (TLS 1.3 over TCP, record headers included)", flush=True)
        host = holder["host"] = Host(env, results, scratch, conf)
        threading.Thread(target=sample, args=(stop, results / "ss.jsonl", host), daemon=True).start()
        try:
            with open(results / "switch.jsonl", "a") as switches:
                for i, (profile, slot_s) in enumerate(segments):
                    segment(host, i, profile, slot_s, warm_s, log, switches)
        except RuntimeError as e:
            print(f"h2.sh: stopped: {e}", flush=True)
            return 5
        finally:
            stop.set()
            host.restore()
            print(f"restored {h3_ms()}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
