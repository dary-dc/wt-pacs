#!/usr/bin/env python3
"""Reads a first_version.py --servers run against docs/native/evidence/first-version-trial.md §6: one line a run into
OUT/transfer.tsv, then each server's ranges per cell and arm on standard output.

  transfer_rows.py OUT    (after first_version_rows.py OUT/NAME for each server)
"""
import json
import subprocess
import sys
from pathlib import Path

from first_version_rows import rows, steps

COLUMNS = ["server", "cell", "round", "arm", "first_s", "again_s", "jump_wait_s", "late_n", "late_s",
           "probe_rtt", "old_port_kb"]


def ask_to_last(rs, frame, nth):
    """The `nth` ask of `frame` to the frame's next last byte, in s; None if either is missing."""
    asks = [t for t, e, f, _, _ in rs if e == "ask" and f == frame]
    if len(asks) <= nth:
        return None
    last = [t for t, e, f, _, _ in rs if e == "last_byte" and f == frame and t > asks[nth]]
    return round(last[0] - asks[nth], 4) if last else None


def probe_rtt(run):
    """Connections whose controller was in ProbeRtt within its first 2 s."""
    path = run / "cc.jsonl"
    if not path.exists():
        return None
    conns = {json.loads(line)["conn"] for line in path.read_text().splitlines()
             if json.loads(line).get("mode") == "ProbeRtt" and json.loads(line)["t_us"] < 2_000_000}
    return len(conns)


def old_port_kb(run):
    """kB the server sent on the mobile link after Wi-Fi was lost to a port other than the one that took most."""
    pcap = run / "cell.pcap"
    if not pcap.exists():
        return None
    lost = steps(run / "switch.tsv").get("wifi_lost")
    text = subprocess.run(["tcpdump", "-r", str(pcap), "-n", "-tt"], capture_output=True, text=True).stdout
    by_port = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) < 8 or parts[1] != "IP" or not parts[2].endswith(".4433") or "length" not in parts:
            continue
        if lost and float(parts[0]) < lost[1]:
            continue
        port = parts[4].rstrip(":").rsplit(".", 1)[1]
        by_port[port] = by_port.get(port, 0) + int(parts[parts.index("length") + 1])
    sizes = sorted(by_port.values())
    return round(sum(sizes[:-1]) / 1000, 1)


def one(server, run_line, out):
    run = out / server / run_line["cell"] / f"{int(run_line['round']):02d}-{run_line['arm']}"
    rs = rows(run / "rows.tsv")
    again = ask_to_last(rs, 32, 1) if run_line["cell"] == "W-jump" and run_line["arm"] != "move" else None
    return dict(server=server, cell=run_line["cell"], round=run_line["round"], arm=run_line["arm"],
                first_s=ask_to_last(rs, 0, 0), again_s=again, jump_wait_s=run_line["jump_wait_s"] or None,
                late_n=run_line["late_n"], late_s=run_line["late_s"], probe_rtt=probe_rtt(run),
                old_port_kb=old_port_kb(run))


def load(out):
    lines = []
    for runs in sorted(out.glob("*/runs.tsv")):
        head, *body = runs.read_text().splitlines()
        names = head.split("\t")
        lines += [one(runs.parent.name, dict(zip(names, b.split("\t"))), out) for b in body]
    return lines


def span(values):
    vs = sorted(float(v) for v in values if v not in (None, ""))
    return f"{vs[0]:.3f}-{vs[-1]:.3f} (median {vs[len(vs) // 2]:.3f}, n {len(vs)})" if vs else "-"


def summary(lines):
    out = []
    for cell in sorted({line["cell"] for line in lines}):
        for arm in ("reconnect", "make-before-break", "move"):
            for server in sorted({line["server"] for line in lines}):
                ls = [x for x in lines if (x["cell"], x["arm"], x["server"]) == (cell, arm, server)]
                if not ls:
                    continue
                late = [x for x in ls if x["late_n"] not in ("0", "")]
                probes = [x["probe_rtt"] for x in ls if x["probe_rtt"] is not None]
                out.append(f"{cell} {arm} {server}: first frame {span(x['first_s'] for x in ls)};"
                           f" frame asked again {span(x['again_s'] for x in ls)}; jump wait {span(x['jump_wait_s'] for x in ls)};"
                           f" late in {len(late)} of {len(ls)}; ProbeRtt at start in {sum(p > 0 for p in probes)} of {len(probes)}")
    return out


def main():
    out = Path(sys.argv[1])
    lines = load(out)
    with open(out / "transfer.tsv", "w") as f:
        f.write("\t".join(COLUMNS) + "\n")
        for line in lines:
            f.write("\t".join("" if line[c] is None else str(line[c]) for c in COLUMNS) + "\n")
    print("\n".join(summary(lines)))


if __name__ == "__main__":
    main()
