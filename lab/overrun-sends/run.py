#!/usr/bin/env python3
"""Chrome's loopback fill against the server under each congestion controller, with the receiver's socket drops read
around each fill. Reuses lab/recv-cost/run.py's series, page and Chrome arm as written.
docs/transport/evidence/sends-to-a-receiver-behind.md

    lab/overrun-sends/run.py make DIR
    lab/overrun-sends/run.py run DIR --rounds 7 --out rows.jsonl
    lab/overrun-sends/run.py summary rows.jsonl
"""
import argparse
import importlib.util
import json
import os
import statistics
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("recv_cost", os.path.join(HERE, "../recv-cost/run.py"))
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)

ARMS = ["bbr", "bbr-bound", "cubic"]
SERIES = "f250k"
PACKETS_NEEDED = 141_000  # sent to a lossless quinn reader of this series at mtu=1452, computer-receive-cost.md §5.1


def udp_snmp():
    lines = [ln.split() for ln in open("/proc/net/snmp") if ln.startswith("Udp:")]
    return dict(zip(lines[0][1:], map(int, lines[1][1:])))


def sockets_on(port):
    """(reader sockets, server sockets) on loopback `port`: each {inode: (rx_queue bytes, drops)} from /proc/net/udp."""
    reader, server = {}, {}
    for ln in list(open("/proc/net/udp"))[1:]:
        f = ln.split()
        local, remote = int(f[1].split(":")[1], 16), int(f[2].split(":")[1], 16)
        entry = (int(f[4].split(":")[1], 16), int(f[-1]))
        if remote == port:
            reader[f[9]] = entry
        elif local == port:
            server[f[9]] = entry
    return reader, server


class Watch:
    """Polls the sockets on `port` until stopped: the largest receive queue seen and the last drop count of each."""

    def __init__(self, port):
        self.port, self.stop, self.reader, self.server, self.reader_rcvbuf = port, threading.Event(), {}, {}, None
        self.thread = threading.Thread(target=self.poll, daemon=True)
        self.thread.start()

    def poll(self):
        while not self.stop.wait(0.02):
            reader, server = sockets_on(self.port)
            for seen, now in ((self.reader, reader), (self.server, server)):
                for inode, (queue, drops) in now.items():
                    peak = seen.get(inode, (0, 0))[0]
                    seen[inode] = (max(peak, queue), drops)
            if reader and self.reader_rcvbuf is None:
                self.reader_rcvbuf = rcvbuf(self.port)

    def end(self):
        self.stop.set()
        self.thread.join()
        total = lambda seen, i: sum(v[i] for v in seen.values())  # noqa: E731
        return {"reader_drops": total(self.reader, 1), "reader_peak_queue": max((v[0] for v in self.reader.values()), default=0),
                "reader_sockets": len(self.reader), "reader_rcvbuf": self.reader_rcvbuf,
                "server_drops": total(self.server, 1)}


def rcvbuf(port):
    """The reader socket's receive buffer limit in bytes (ss's skmem rb), or None where ss is missing."""
    try:
        out = subprocess.run(["ss", "-H", "-uamn", "dport", "=", f":{port}"], capture_output=True, text=True).stdout
    except OSError:
        return None
    for part in out.replace("(", ",").replace(")", ",").split(","):
        if part.startswith("rb") and part[2:].isdigit():
            return int(part[2:])
    return None


def path_counts(server_path):
    return {k: int(v) for k, v in (p.split("=") for p in (server_path or "").split()) if v.isdigit()}


def visit(congestion, rnd, series_dir, tmp, cert_hash, page):
    d = os.path.join(series_dir, SERIES)
    digests = open(os.path.join(d, "digests.txt")).read().split()
    port = rc.free_udp()
    flags = ["--port", str(port), "--bind", "127.0.0.1", "--series", os.path.join(d, f"{SERIES}.sbnd"),
             "--cert-pem", os.path.join(tmp, "cert.pem"), "--key-pem", os.path.join(tmp, "key.pem"),
             "--congestion", congestion]
    server = subprocess.Popen(rc.pinned("server", [rc.SERVER, *flags]), stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True)
    banner = []
    for line in server.stdout:
        banner.append(line.strip())
        if line.startswith("transport="):
            break
    if server.poll() is not None:
        sys.exit(f"series-server exited {server.returncode}: {' '.join(flags)}")
    paths = []
    threading.Thread(target=lambda: [paths.append(rc.ANSI.sub("", ln).strip()) for ln in server.stdout
                                     if "session path" in ln], daemon=True).start()
    row = {"round": rnd, "cell": "loop-250k", "arm": congestion, "platform": sys.platform, "server_flags": flags[-2:]}
    before, watch = udp_snmp(), Watch(port)
    got, _ = rc.chrome_fill(row, f"https://127.0.0.1:{port}/", cert_hash, len(digests), page, tmp, server)
    row.update(watch.end())
    after = udp_snmp()
    row.update({f"snmp_{k}": after[k] - before[k] for k in ("RcvbufErrors", "InErrors", "InDatagrams")})
    if got is not None:
        row["exact"] = sum(a == b for a, b in zip(got, digests))
    time.sleep(0.2)
    rc.kill_tree(server)
    row["server_path"] = paths[-1].split("session path", 1)[1].strip() if paths else None
    counts = path_counts(row["server_path"])
    if "sent" in counts:
        row.update(sent=counts["sent"], lost=counts.get("lost"), congestion_events=counts.get("congestion_events"),
                   sent_per_needed=round(counts["sent"] / PACKETS_NEEDED, 3))
    row["mb"] = round(rc.SERIES[SERIES][0] * rc.SERIES[SERIES][1] / 1e6, 3)
    if "fill_ms" in row:
        row["mb_per_s"] = round(row["mb"] / row["fill_ms"] * 1e3, 1)
    return row, banner


def run(args):
    page = rc.Page()
    tmp = tempfile.mkdtemp(prefix="overrun-sends-")
    cert_hash = rc.make_cert(tmp)
    sysctl = {k: open(f"/proc/sys/net/core/{k}").read().strip() for k in ("rmem_max", "rmem_default")}
    print(json.dumps({"platform": sys.platform, "cores": rc.psutil.cpu_count(), "arms": ARMS, "pin": rc.PIN,
                      "chrome": rc.CHROME, **sysctl}), flush=True)
    for rnd in range(args.first_round, args.first_round + args.rounds):
        for congestion in rc.order(ARMS, rnd):
            row, banner = visit(congestion, rnd, args.dir, tmp, cert_hash, page)
            row.update(at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **sysctl)
            with open(args.out, "a") as f:
                f.write(json.dumps(row) + "\n")
            print(json.dumps({k: row.get(k) for k in ("round", "arm", "fill_ms", "sent_per_needed", "lost",
                                                      "reader_drops", "snmp_RcvbufErrors", "reader_rcvbuf",
                                                      "exact", "error")}), flush=True)


def summary(paths):
    rows = [json.loads(line) for path in paths for line in open(path) if line.strip()]

    def stat(v, fmt="{:.0f}"):
        v = sorted(x for x in v if x is not None)
        return f"{fmt.format(statistics.median(v))} [{fmt.format(v[0])}–{fmt.format(v[-1])}]" if v else "—"

    print("| arm | n | exact | sent per packet needed | lost | congestion events | reader socket drops |"
          " RcvbufErrors | reader rcvbuf, B | fill, ms | fill ÷ bbr's, by round |")
    print("| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |")
    bbr = {r["round"]: r["fill_ms"] for r in rows if r["arm"] == "bbr" and "fill_ms" in r}
    for arm in ARMS:
        rs = [r for r in rows if r["arm"] == arm]
        ok = [r for r in rs if "fill_ms" in r]
        col = lambda k: [r.get(k) for r in ok]  # noqa: E731
        ratio = [r["fill_ms"] / bbr[r["round"]] for r in ok if r["round"] in bbr]
        print(f"| {arm} | {len(ok)}/{len(rs)} | {sum(r.get('exact', 0) for r in rs)}/{sum(r.get('frames', 0) for r in rs)} |"
              f" {stat(col('sent_per_needed'), '{:.3f}')} | {stat(col('lost'))} | {stat(col('congestion_events'))} |"
              f" {stat(col('reader_drops'))} | {stat(col('snmp_RcvbufErrors'))} | {stat(col('reader_rcvbuf'))} |"
              f" {stat(col('fill_ms'))} | {stat(ratio, '{:.3f}')} |")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("dir")
    r = sub.add_parser("run")
    r.add_argument("dir")
    r.add_argument("--rounds", type=int, default=7)
    r.add_argument("--first-round", type=int, default=0)
    r.add_argument("--out", default="rows.jsonl")
    s = sub.add_parser("summary")
    s.add_argument("rows", nargs="+")
    args = ap.parse_args()
    if args.cmd == "make":
        rc.make(args.dir)
    elif args.cmd == "run":
        run(args)
    else:
        summary(args.rows)


if __name__ == "__main__":
    main()
