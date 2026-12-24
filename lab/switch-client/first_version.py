#!/usr/bin/env python3
"""The trial of docs/native/evidence/first-version.md §5: emulated.py's namespaces, each path shaped to R = 80 ms and
20 Mbit/s, the three arms in a seeded order per round, one directory of rows per run.

  first_version.py OUT --seed N [--cells W-read,B-dead] [--rounds 12] [--bin DIR] [--servers A=DIR,B=DIR] [--depths 1,2]
                   [--arms reconnect,make-before-break,move] [--trace] [--no-netem]
  --servers    each round runs every arm against each named series-server build, all in one seeded order; a server's
               runs go under OUT/NAME, read by first_version_rows.py OUT/NAME
  --depths     the same for the reader's frames ahead (`--ahead`): a depth's runs go under OUT/kK (OUT/NAME-kK with --servers)
  --arms       the arms run, the first three by default; `native` is client/native's reconnect, each frame checked
  --trace      the server's controller trace (a telemetry build) and the client's mobile link captured, per run
  --no-netem   the links unshaped, for a kernel without sch_netem (a dry run: no wait from it is read)

Root, iproute2, nftables, openssl (tcpdump with --trace); series-server, pack-series and switch-client built in --bin first.
"""
import argparse
import os
import random
import signal
import subprocess
import threading
import time
from pathlib import Path

import emulated
from emulated import CELL_GW, CELL_TABLE, WIFI, WIFI_GW, WIFI_TABLE, ip

ONE_WAY_MS = 40  # R = 80 ms
RATE = "20mbit"
FRAME_BYTES = 593 * 1024  # dbts_a1's per-frame size
FRAMES = 48
PACE_S = 0.937
S_S = 0.2  # Wi-Fi lost to the new path usable
OLD_ALIVE_S = 2.0
DEAD_S = 0.5
WARM = 4  # the read cells switch after frame 4's ask
JUMP = (3, 32)
ARMS = {
    "reconnect": ["--mode", "plain-reconnect"],
    "make-before-break": ["--mode", "reconnect"],
    "move": ["--mode", "migrate"],
    "native": ["--mode", "native", "--silence-ms", "3000"],  # the native client's own reconnect and its silence
}
READ = ["--ask", "pace", "--pace-ms", "937", "--ahead", "1", "--frames", "0-11"]
JUMPER = ["--ask", "pace", "--pace-ms", "937", "--ahead", "1", "--frames", f"0-{JUMP[1] + 3}", "--jump", "%d:%d" % JUMP]
CELLS = {  # (networks before, the reader, the switch's moment, the switch)
    "W-read": ("lost", READ, "phase", "wifi-lost"),
    "W-jump": ("lost", JUMPER, "half", "wifi-lost"),
    "B-read": ("appears", READ, "phase", "wifi-back"),
    "B-jump": ("appears", JUMPER, "half", "wifi-back"),
    "B-dead": ("appears", READ, "phase-0.30", "wifi-back-dead"),
    "W-early": ("lost", ["--ask", "pace", "--pace-ms", "937", "--ahead", "4", "--frames", "0-9"], "early", "wifi-lost"),
    "W-read-edge": ("lost", READ, "phase-edge", "wifi-lost"),
}
PHASES_S = {"phase-0.30": (0, 0.30), "phase-edge": (0.29, 0.35)}  # φ's range where not 0 to PACE_S
SERVER_LOG = "packets lost|PTO fired|migration initiated|new path validated|path validation failed|cert_sha256|ERROR|WARN"


def shape():
    for ns, dev in (("sw-rt", "r-wifi"), ("sw-cli", "wifi"), ("sw-rt", "r-cell"), ("sw-cli", "cell")):
        subprocess.run(["ip", "netns", "exec", ns, "tc", "qdisc", "add", "dev", dev, "root", "netem",
                        "delay", f"{ONE_WAY_MS}ms", "rate", RATE, "limit", "10000"], check=True)


def step(log, name, ns=None, script=None):
    log.write(f"{time.monotonic_ns()}\t{time.time_ns()}\t{name}\n")
    log.flush()
    if script is not None and ns == "nft":
        subprocess.run(["ip", "netns", "exec", "sw-rt", "nft", "-f", "-"], input=script, text=True, check=True)
    elif script is not None:
        ip(ns, script)


def switch(kind, log):
    """The scripted change; each step's CLOCK_MONOTONIC and CLOCK_REALTIME in ns into `log`."""
    if kind == "wifi-lost":
        step(log, "wifi_lost", "sw-cli", f"addr flush dev wifi\nroute flush table {WIFI_TABLE}\nroute del default")
        time.sleep(S_S)
        step(log, "new_path", "sw-cli", f"route add default via {CELL_GW} dev cell")
        return
    if kind == "wifi-back-dead":
        dead = 'table ip dead {\n chain dark {\n  type filter hook forward priority -10;\n  iifname "r-wifi" drop\n  oifname "r-wifi" drop\n }\n}\n'
        step(log, "dead_on", "nft", dead)
    step(log, "new_path", "sw-cli", f"""addr add {WIFI}/24 dev wifi
route add default via {WIFI_GW} dev wifi table {WIFI_TABLE}
route replace default via {WIFI_GW} dev wifi
neigh replace {WIFI_GW} lladdr {emulated.mac("sw-rt", "r-wifi")} dev wifi nud permanent""")
    alive = OLD_ALIVE_S
    if kind == "wifi-back-dead":
        time.sleep(DEAD_S)
        step(log, "dead_off", "nft", "delete table ip dead")
        alive -= DEAD_S
    time.sleep(alive)
    step(log, "old_path_ends", "sw-cli", f"route flush table {CELL_TABLE}")


def rows_of(path):
    lines = path.read_text().splitlines()[1:] if path.exists() else []
    return [line.split("\t") for line in lines if line.count("\t") == 4]


def mono_ns(rows, t_us):
    """A rows' time on CLOCK_MONOTONIC, through the client's `clock` row."""
    clock = next(int(r[4].split("=")[1]) for r in rows if r[1] == "clock")
    return clock + int(t_us) * 1000


def wait_row(client, rows_path, event, frame):
    """The rows once `event` for `frame` is written; None if the client ends first."""
    while client.poll() is None:
        rows = rows_of(rows_path)
        if any(r[1] == event and r[2] == str(frame) for r in rows):
            return rows
        time.sleep(0.002)
    return None


def sleep_until_ns(mono):
    time.sleep(max(0, mono - time.monotonic_ns()) / 1e9)


def drive(client, rows_path, moment, kind, phi_s, log):
    """Waits for the cell's moment, then switches: `phi_s` after frame WARM's ask, at half of the jumped-to frame
    (the client's SIGUSR1), or 0.5 s after frame 0 is whole."""
    if moment.startswith("phase"):
        rows = wait_row(client, rows_path, "ask", WARM)
        if rows is None:
            return
        ask = next(r for r in rows if r[1] == "ask" and r[2] == str(WARM))
        sleep_until_ns(mono_ns(rows, ask[0]) + int(phi_s * 1e9))
    elif moment == "half":
        if signal.sigtimedwait({signal.SIGUSR1}, 60) is None:
            return
    else:
        rows = wait_row(client, rows_path, "last_byte", 0)
        if rows is None:
            return
        last = next(r for r in rows if r[1] == "last_byte" and r[2] == "0")
        sleep_until_ns(mono_ns(rows, last[0]) + int(0.5e9))
    if client.poll() is None:
        switch(kind, log)


def server_gone():
    """Until the server has exited, not only its shell: it drains its connections first, holding the port."""
    deadline = time.monotonic() + 30
    while subprocess.run(["pgrep", "-x", "series-server"], capture_output=True).returncode == 0:
        if time.monotonic() > deadline:
            raise SystemExit("the server did not exit")
        time.sleep(0.05)


def at_depth(reader, ahead):
    i = reader.index("--ahead")
    return [*reader[:i + 1], str(ahead), *reader[i + 2:]]


def variants(servers, depths):
    """Each (server, depth) by its directory's name: NAME, kK or NAME-kK."""
    return {"-".join(x for x in (name, k and f"k{k}") if x): (bin_, k) for name, bin_ in servers.items() for k in depths}


def run(bench, d, cell, arm, phi_s, server_bin=None, trace=False, ahead=None):
    networks, reader, moment, kind = CELLS[cell]
    reader = at_depth(reader, ahead) if ahead else reader
    d.mkdir(parents=True, exist_ok=True)
    emulated.before(networks)
    capture = None
    if trace:
        os.environ.update(WTPACS_CC_TRACE=str(d / "cc.jsonl"), WTPACS_LOSS_TRACE=str(d / "loss.jsonl"))
        capture = subprocess.Popen(["ip", "netns", "exec", "sw-cli", "tcpdump", "-i", "cell", "-n", "-s", "96",
                                    "-w", str(d / "cell.pcap"), "udp"], stderr=subprocess.DEVNULL)
    bench.start_server(d / "server.log", server_bin=server_bin)
    while signal.sigtimedwait({signal.SIGUSR1}, 0) is not None:
        pass
    rows = d / "rows.tsv"
    half = ["--switch", f"half:{JUMP[1]}=kill -USR1 {os.getpid()}"] if moment == "half" else []
    checked = ["--bundle", str(bench.series / "s.sbnd")] if arm == "native" else []
    client = subprocess.Popen(
        ["ip", "netns", "exec", "sw-cli", str(bench.bin / "switch-client"), "--url", f"https://{emulated.SERVER}:4433/",
         "--cert-sha256", bench.cert_hash(), "--rows", str(rows), "--timeout-s", "60", "--trigger", "os",
         *ARMS[arm], *checked, *reader, *half],
        stdout=subprocess.DEVNULL, stderr=open(d / "client.log", "w"))
    try:
        with open(d / "switch.tsv", "w") as log:
            log.write(f"{time.monotonic_ns()}\t{time.time_ns()}\tstart {cell} {arm} phi_ms={phi_s * 1000:.0f}\n")
            drive(client, rows, moment, kind, phi_s, log)
            client.wait()
            log.write(f"{time.monotonic_ns()}\t{time.time_ns()}\tend\n")
    finally:
        client.kill() if client.poll() is None else None
        subprocess.run(["ip", "netns", "exec", "sw-rt", "nft", "delete", "table", "ip", "dead"], capture_output=True)
        bench.stop_server()
        server_gone()
        if capture:
            capture.terminate()
            capture.wait()
    return client.wait()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--cells", default=",".join(CELLS))
    p.add_argument("--rounds", type=int, default=12)
    p.add_argument("--bin", type=Path, default=Path(__file__).resolve().parents[2] / "target/release")
    p.add_argument("--servers", default="")
    p.add_argument("--depths", default="")
    p.add_argument("--arms", default="reconnect,make-before-break,move")
    p.add_argument("--trace", action="store_true")
    p.add_argument("--no-netem", action="store_true")
    a = p.parse_args()
    servers = dict(s.split("=", 1) for s in a.servers.split(",") if s) or {"": None}
    servers = variants(servers, [int(k) for k in a.depths.split(",") if k] or [None])
    a.out.mkdir(parents=True, exist_ok=True)
    signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGUSR1})
    sizes = a.out / "sizes.tsv"
    sizes.write_text("".join(f"{i}\t{FRAME_BYTES}\n" for i in range(FRAMES)))
    emulated.SERVER_LOG = SERVER_LOG + ("|draining|connection closed" if a.trace else "")
    bench = emulated.Bench(a.out, a.bin.resolve(), sizes)
    emulated.topology(0, False)
    if not a.no_netem:
        shape()
    stop = threading.Event()
    threading.Thread(target=emulated.cpu_sampler, args=(a.out / "cpu.tsv", stop), daemon=True).start()
    failed = 0
    for cell in a.cells.split(","):
        n = list(CELLS).index(cell)
        rng = random.Random(a.seed * 100 + n)
        lo, hi = PHASES_S.get(CELLS[cell][2], (0, PACE_S))
        orders = {}
        for name in servers:
            (a.out / name / cell).mkdir(parents=True, exist_ok=True)
            orders[name] = open(a.out / name / cell / "order.tsv", "a")
            orders[name].write(f"# seed {a.seed} cell {cell} generator {a.seed * 100 + n}\n")
        for r in range(a.rounds):
            runs = [(arm, name) for arm in a.arms.split(",") for name in servers]
            rng.shuffle(runs)
            phi_s = rng.uniform(lo, hi)
            for arm, name in runs:
                server, ahead = servers[name]
                bin_ = Path(server).resolve() if server else None
                code = run(bench, a.out / name / cell / f"{r:02d}-{arm}", cell, arm, phi_s, bin_, a.trace, ahead)
                orders[name].write(f"{r}\t{arm}\t{phi_s * 1000:.0f}\t{code}\n")
                orders[name].flush()
                failed += code != 0
        for order in orders.values():
            order.close()
    stop.set()
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
