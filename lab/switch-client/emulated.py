#!/usr/bin/env python3
"""The emulated switch of docs/native/evidence/migration-arms-emulated.md: three network namespaces, the arms in a
seeded order, one directory of rows per run.

  emulated.py OUT --sizes sizes.tsv round --cell lost-0|lost-500|appears --loss 0|1 --ask pace|fill --rounds 20 --seed N
              [--arms C0,C0-ka,E-err]   the arms each round shuffles (C0-ka: docs/native/evidence/client-keep-alive-netem.md)
              [--builds old=DIR,new=DIR]   each arm on each build's switch-client and series-server, the server
              started for each run; [--client-capture] the client's sends and receipts as its namespace's
              netfilter sees them, before netem (docs/native/evidence/c0-fill-moves.md)
  emulated.py OUT --sizes sizes.tsv once --cell lost-0 --arm C0 [--bind 10.9.0.1] [--zero-rtt] [--port-change]
  --no-netem   the links unshaped, for a kernel without sch_netem (a dry run: no wait from it is read)

Root, iproute2, nftables, tcpdump and openssl; series-server, pack-series and switch-client built in --bin first.
"""
import argparse
import os
import random
import subprocess
import threading
import time
from pathlib import Path

SERVER = "10.9.0.1"
WIFI, CELL = "10.1.0.2", "10.2.0.2"
WIFI_GW, CELL_GW = "10.1.0.1", "10.2.0.1"
WIFI_TABLE, CELL_TABLE = 101, 102
OLD_PATH_KEPT_S = 5.0
WARM_FRAMES = 8
PACE_MS = 937
FRAMES = "0-55"
ARMS = {
    "C0": ["--mode", "none", "--trigger", "os"],
    "C0-ka": ["--mode", "none", "--trigger", "os", "--keep-alive-ms", "1500"],
    "D1": ["--mode", "reconnect", "--trigger", "os"],
    "E-os": ["--mode", "migrate", "--trigger", "os"],
    "E-err": ["--mode", "migrate", "--trigger", "stall"],
}
SERVER_LOG = "migration initiated|new path validated|path validation failed|ask written|cert_sha256|ERROR|WARN"


def sh(*args, check=True):
    return subprocess.run(args, check=check, capture_output=True, text=True).stdout


def ip(ns, script):
    """Runs `script`, one `ip` command per line, in namespace `ns`; a failed line is ignored (a route already gone)."""
    subprocess.run(["ip", "-n", ns, "-force", "-batch", "-"], input=script, capture_output=True, text=True)


def mac(ns, dev):
    return sh("ip", "-n", ns, "-br", "link", "show", "dev", dev).split()[2]


def neighbours():
    """Each link's neighbour fixed, so no first send after a switch waits a round trip for ARP (a cellular link has
    none) and the switch costs what the protocol scripts and nothing else."""
    ip("sw-cli", f"""neigh replace {WIFI_GW} lladdr {mac("sw-rt", "r-wifi")} dev wifi nud permanent
neigh replace {CELL_GW} lladdr {mac("sw-rt", "r-cell")} dev cell nud permanent""")
    ip("sw-rt", f"""neigh replace {WIFI} lladdr {mac("sw-cli", "wifi")} dev r-wifi nud permanent
neigh replace {CELL} lladdr {mac("sw-cli", "cell")} dev r-cell nud permanent""")


def topology(loss, netem):
    for ns in ("sw-cli", "sw-rt", "sw-srv"):
        subprocess.run(["ip", "netns", "del", ns], capture_output=True)
        sh("ip", "netns", "add", ns)
    sh("ip", "link", "add", "wifi", "netns", "sw-cli", "type", "veth", "peer", "name", "r-wifi", "netns", "sw-rt")
    sh("ip", "link", "add", "cell", "netns", "sw-cli", "type", "veth", "peer", "name", "r-cell", "netns", "sw-rt")
    sh("ip", "link", "add", "r-srv", "netns", "sw-rt", "type", "veth", "peer", "name", "s-rt", "netns", "sw-srv")
    ip("sw-rt", f"""addr add {WIFI_GW}/24 dev r-wifi
addr add {CELL_GW}/24 dev r-cell
addr add 10.9.1.1/24 dev r-srv
link set lo up
link set r-wifi up
link set r-cell up
link set r-srv up
route add {SERVER}/32 via 10.9.1.2""")
    sh("ip", "netns", "exec", "sw-rt", "sysctl", "-qw", "net.ipv4.ip_forward=1")
    ip("sw-srv", f"""addr add {SERVER}/32 dev lo
addr add 10.9.1.2/24 dev s-rt
link set lo up
link set s-rt up
route add default via 10.9.1.1""")
    # A source rule per network and an unreachable rule after it: a socket bound to a network's address never falls
    # through to another network's route (Android's netd: RULE_PRIORITY_UNREACHABLE, migration-arms-emulated.md).
    ip("sw-cli", f"""link set lo up
link set wifi up
link set cell up
rule add pref 1000 from {WIFI} lookup {WIFI_TABLE}
rule add pref 1001 from {CELL} lookup {CELL_TABLE}
rule add pref 32000 from {WIFI} unreachable
rule add pref 32001 from {CELL} unreachable""")
    if netem:
        for ns, dev, ms, lossy in (("sw-rt", "r-wifi", 20, False), ("sw-cli", "wifi", 20, False),
                                   ("sw-rt", "r-cell", 40, True), ("sw-cli", "cell", 40, True)):
            extra = ["loss", f"{loss}%"] if lossy and loss else []
            sh("ip", "netns", "exec", ns, "tc", "qdisc", "add", "dev", dev, "root", "netem",
               "delay", f"{ms}ms", "rate", "50mbit", "limit", "10000", *extra)


def before(cell):
    """The client's networks before the switch: Wi-Fi the default with mobile up beside it, or mobile alone."""
    ip("sw-cli", f"""addr flush dev wifi
route flush table {WIFI_TABLE}
route flush table {CELL_TABLE}
route del default
addr replace {CELL}/24 dev cell
route add default via {CELL_GW} dev cell table {CELL_TABLE}""")
    neighbours()
    if cell.startswith("lost"):
        ip("sw-cli", f"""addr add {WIFI}/24 dev wifi
route add default via {WIFI_GW} dev wifi table {WIFI_TABLE}
route add default via {WIFI_GW} dev wifi""")
    else:
        ip("sw-cli", f"route add default via {CELL_GW} dev cell")


def switch(cell, log):
    """The scripted switch; each step's CLOCK_MONOTONIC and CLOCK_REALTIME in ns into `log`."""
    def step(name, script):
        log.write(f"{time.monotonic_ns()}\t{time.time_ns()}\t{name}\n")
        log.flush()
        ip("sw-cli", script)

    if cell.startswith("lost"):
        s_emul = int(cell.split("-")[1]) / 1000
        step("wifi_lost", f"addr flush dev wifi\nroute flush table {WIFI_TABLE}\nroute del default")
        time.sleep(s_emul)
        step("default_cell", f"route add default via {CELL_GW} dev cell")
    else:
        step("wifi_appears", f"""addr add {WIFI}/24 dev wifi
route add default via {WIFI_GW} dev wifi table {WIFI_TABLE}
route replace default via {WIFI_GW} dev wifi
neigh replace {WIFI_GW} lladdr {mac("sw-rt", "r-wifi")} dev wifi nud permanent""")
        time.sleep(OLD_PATH_KEPT_S)
        step("cell_default_removed", f"route flush table {CELL_TABLE}")
    log.write(f"{time.monotonic_ns()}\t{time.time_ns()}\tswitched\n")


def port_change(log):
    """A NAT rebinding seen by the server: the client's one socket's port rewritten in the router, both ways."""
    port = sh("ip", "netns", "exec", "sw-cli", "ss", "-uanH").split()[3].rsplit(":", 1)[1]  # the client's one socket
    new = str(30000 + (int(port) + 7) % 10000)
    log.write(f"{time.monotonic_ns()}\t{time.time_ns()}\tport_change {port}->{new}\n")
    rules = f"""table ip rebind {{
  chain pre {{ type filter hook prerouting priority -300;
    ip daddr {SERVER} udp sport {port} udp sport set {new}
    ip saddr {SERVER} udp dport {new} udp dport set {port}
  }}
}}"""
    subprocess.run(["ip", "netns", "exec", "sw-rt", "nft", "-f", "-"], input=rules, check=True, text=True)


def client_sends(pcap):
    """The client's datagrams to and from the server on `cell` logged by netfilter, so a send is timed before the client's
    netem delays it (a tap on `cell` sees it after); NFLOG pcap, each message flushed at once and so timed as it leaves,
    the first 100 each way then 200 a second, so the log keeps up with a fill (c0-fill-moves.md, attempt 1)."""
    log = "limit rate 200/second burst 100 packets log group 7 snaplen 64 queue-threshold 1"
    rules = f"""table ip sent {{
  chain out {{ type filter hook output priority 0; ip saddr {CELL} ip daddr {SERVER} udp dport 4433 {log}; }}
  chain in {{ type filter hook input priority 0; ip saddr {SERVER} ip daddr {CELL} udp sport 4433 {log}; }}
}}"""
    subprocess.run(["ip", "netns", "exec", "sw-cli", "nft", "delete", "table", "ip", "sent"], capture_output=True)
    subprocess.run(["ip", "netns", "exec", "sw-cli", "nft", "-f", "-"], input=rules, check=True, text=True)
    return subprocess.Popen(["ip", "netns", "exec", "sw-cli", "tcpdump", "-Z", "root", "-i", "nflog:7", "-n", "-w",
                             str(pcap)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def cpu_sampler(out, stop):
    """Each core's busy share per second, from /proc/stat, until `stop` is set."""
    def read():
        rows = [line.split() for line in open("/proc/stat") if line.startswith("cpu") and line[3] != " "]
        return {r[0]: (sum(map(int, r[1:])), int(r[4]) + int(r[5])) for r in rows}

    with open(out, "a") as f:
        last = read()
        while not stop.wait(1.0):
            now = read()
            busy = [1 - (now[c][1] - last[c][1]) / max(1, now[c][0] - last[c][0]) for c in sorted(now)]
            f.write(f"{time.monotonic_ns()}\t" + "\t".join(f"{b:.3f}" for b in busy) + "\n")
            f.flush()
            last = now


class Bench:
    def __init__(self, out, bin_dir, sizes):
        self.out, self.bin = out, bin_dir
        self.series = out / "series"
        if not (self.series / "s.sbnd").exists():
            self.make_series(sizes)
        self.server = None

    def make_series(self, sizes):
        """Frames of the fixture's sizes, of random bytes: the transport reads lengths, never content."""
        frames = self.series / "frames"
        frames.mkdir(parents=True, exist_ok=True)
        lengths = [int(line.split()[1]) for line in open(sizes) if line[0].isdigit()]
        for i, n in enumerate(lengths):
            (frames / f"{i:03d}.htj2k").write_bytes(os.urandom(n))
        (self.series / "metadata.json").write_text(f'{{"frameCount": {len(lengths)}}}')
        sh(str(self.bin / "pack-series"), "--metadata", str(self.series / "metadata.json"), "--frames", str(frames),
           "--output", str(self.series / "s.sbnd"))
        sh("openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1",
           "-keyout", str(self.out / "key.pem"), "-out", str(self.out / "cert.pem"), "-days", "10", "-nodes",
           "-subj", "/CN=localhost", "-addext", f"subjectAltName=IP:{SERVER}")

    def cert_hash(self):
        der = subprocess.run(["openssl", "x509", "-in", str(self.out / "cert.pem"), "-outform", "DER"],
                             capture_output=True, check=True).stdout
        return subprocess.run(["openssl", "dgst", "-sha256"], input=der, capture_output=True,
                              check=True).stdout.split()[-1].decode()

    def start_server(self, log, bind=None, server_bin=None):
        """The product with its defaults (the dual-stack bind unless `bind`); its path rows filtered into `log`."""
        self.stop_server()
        cmd = (f"RUST_LOG=series_server::transport::link=debug,quinn_proto=trace "
               f"exec ip netns exec sw-srv {server_bin or self.bin}/series-server "
               f"--series {self.series}/s.sbnd --raw-quic --cert-pem {self.out}/cert.pem --key-pem {self.out}/key.pem"
               + (f" --bind {bind}" if bind else ""))
        self.server = subprocess.Popen(
            f"({cmd}) 2>&1 | grep --line-buffered -E '{SERVER_LOG}' >{log}", shell=True, start_new_session=True)
        deadline = time.monotonic() + 30
        while "cert_sha256" not in (log.read_text() if log.exists() else ""):
            if time.monotonic() > deadline:
                raise SystemExit(f"the server did not start: {log}")
            time.sleep(0.1)

    def stop_server(self):
        if self.server:
            os.killpg(self.server.pid, 15)
            self.server.wait()
            self.server = None
            deadline = time.monotonic() + 10
            while sh("ip", "netns", "exec", "sw-srv", "ss", "-uanH", "sport = :4433") and time.monotonic() < deadline:
                time.sleep(0.05)  # the shell is gone before the server has closed its port

    def run(self, run_dir, cell, arm, ask, settle_s=0.0, extra=(), port_change_only=False, both_ways=False,
            bin_dir=None, client_capture=False):
        """One arm across one switch: a fresh connection, warmed by WARM_FRAMES frames, `settle_s` later the switch."""
        run_dir.mkdir(parents=True, exist_ok=True)
        before(cell)
        if bin_dir:
            self.start_server(run_dir / "server.log", server_bin=bin_dir)
        sent = client_sends(run_dir / "client.pcap") if client_capture else None
        rows = run_dir / "rows.tsv"
        snap = "400" if both_ways else "96"
        capture = subprocess.Popen(["ip", "netns", "exec", "sw-rt", "tcpdump", "-Z", "root", "-i", "r-srv", "-s", snap,
                                    "-n", "-w", str(run_dir / "router.pcap"), "udp",
                                    *([] if both_ways else ["dst"]), "port", "4433"],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.3)
        ask_args = ["--ask", "pace", "--pace-ms", str(PACE_MS)] if ask == "pace" else ["--ask", "fill"]
        client = subprocess.Popen(
            ["ip", "netns", "exec", "sw-cli", str((bin_dir or self.bin) / "switch-client"), "--url", f"https://{SERVER}:4433/",
             "--cert-sha256", self.cert_hash(), "--rows", str(rows), "--frames", FRAMES, "--timeout-s", "120",
             *ARMS[arm], *ask_args, *extra],
            stdout=subprocess.DEVNULL, stderr=open(run_dir / "client.log", "w"))
        try:
            self.drive(client, rows, run_dir, f"{cell} {arm} {ask}", settle_s, port_change_only)
        finally:
            client.kill() if client.poll() is None else None
            time.sleep(0.3)
            for c in filter(None, (capture, sent)):
                c.terminate()
                c.wait()
            subprocess.run(["ip", "netns", "exec", "sw-rt", "nft", "delete", "table", "ip", "rebind"],
                           capture_output=True)
        return client.wait()

    def drive(self, client, rows, run_dir, what, settle_s, port_change_only):
        cell = what.split()[0]
        with open(run_dir / "switch.tsv", "w") as log:
            log.write(f"{time.monotonic_ns()}\t{time.time_ns()}\tstart {what} settle_ms={settle_s * 1000:.0f}\n")
            while client.poll() is None and sum(
                    1 for line in (rows.read_text().splitlines() if rows.exists() else []) if "\tlast_byte\t" in line
            ) < WARM_FRAMES:
                time.sleep(0.005)
            time.sleep(settle_s)
            if client.poll() is None:
                port_change(log) if port_change_only else switch(cell, log)
            client.wait()
            log.write(f"{time.monotonic_ns()}\t{time.time_ns()}\tend\n")


def arm_list(value):
    arms = value.split(",")
    if unknown := [arm for arm in arms if arm not in ARMS]:
        raise argparse.ArgumentTypeError(f"no such arm: {', '.join(unknown)}")
    return arms


def build_list(value):
    """`name=DIR,...`: each DIR holds a switch-client and a series-server."""
    return dict((name, Path(d).resolve()) for name, d in (b.split("=", 1) for b in value.split(",")))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--sizes", type=Path, required=True)
    p.add_argument("--bin", type=Path, default=Path(__file__).resolve().parents[2] / "target/release")
    p.add_argument("--no-netem", action="store_true")
    sub = p.add_subparsers(dest="what", required=True)
    r = sub.add_parser("round")
    r.add_argument("--cell", required=True, choices=["lost-0", "lost-500", "appears"])
    r.add_argument("--loss", type=int, default=0)
    r.add_argument("--ask", default="pace", choices=["pace", "fill"])
    r.add_argument("--rounds", type=int, default=20)
    r.add_argument("--seed", type=int, required=True)
    r.add_argument("--arms", type=arm_list, default=["C0", "D1", "E-os", "E-err"])
    r.add_argument("--builds", type=build_list, default={})
    r.add_argument("--client-capture", action="store_true")
    o = sub.add_parser("once")
    o.add_argument("--cell", default="lost-0", choices=["lost-0", "lost-500", "appears"])
    o.add_argument("--arm", required=True, choices=list(ARMS))
    o.add_argument("--loss", type=int, default=0)
    o.add_argument("--ask", default="pace", choices=["pace", "fill"])
    o.add_argument("--bind")
    o.add_argument("--zero-rtt", action="store_true")
    o.add_argument("--port-change", action="store_true")
    o.add_argument("--settle-ms", type=int, default=0)
    o.add_argument("--name", required=True)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    bench = Bench(a.out.resolve(), a.bin.resolve(), a.sizes)
    topology(a.loss, not a.no_netem)
    stop = threading.Event()
    threading.Thread(target=cpu_sampler, args=(a.out / "cpu.tsv", stop), daemon=True).start()
    failed = 0
    try:
        if a.what == "once":
            d = a.out / a.name
            d.mkdir(parents=True, exist_ok=True)
            bench.start_server(d / "server.log", a.bind)
            extra = ["--zero-rtt"] if a.zero_rtt else []
            failed = bench.run(d, a.cell, a.arm, a.ask, a.settle_ms / 1000, extra, a.port_change, True) != 0
        else:
            cell = f"{a.cell}-loss{a.loss}-{a.ask}"
            d = a.out / cell
            d.mkdir(parents=True, exist_ok=True)
            if not a.builds:
                bench.start_server(d / "server.log")
            rng = random.Random(a.seed)
            with open(d / "order.tsv", "a") as order:
                order.write(f"# seed {a.seed}\n")
                for n in range(a.rounds):
                    runs = [(arm, b) for arm in a.arms for b in a.builds] if a.builds else [(arm, None) for arm in a.arms]
                    rng.shuffle(runs)
                    for arm, b in runs:
                        settle_s = rng.uniform(0, PACE_MS / 1000) if a.ask == "pace" else 0.0
                        name = f"{arm}@{b}" if b else arm
                        code = bench.run(d / f"{n:02d}-{name}", a.cell, arm, a.ask, settle_s,
                                         bin_dir=a.builds.get(b), client_capture=a.client_capture)
                        order.write(f"{n}\t{name}\t{settle_s * 1000:.0f}\t{code}\n")
                        order.flush()
                        failed += code != 0
    finally:
        stop.set()
        bench.stop_server()
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
