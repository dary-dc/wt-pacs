"""Medians by series and arm of the transport-waste rows: docs/transport/evidence/transport-waste.md §6.
    python3 lab/transport-waste/summary.py lab/transport-waste/rows/counted.jsonl"""
import json
import statistics
import sys

SYSCALLS = ["sendmsg", "recvmmsg", "writev", "recvfrom", "epoll_wait", "futex", "write", "preadv2"]


def per_mb(value, row):
    return value / (row["session"]["bytes"] / 1e6)


def plain(rows):
    out = {}
    for r in rows:
        p = r.get("path") or {}
        acks = r["udp_in"] - p["datagrams_tx"] if p else r["udp_in"]
        out.setdefault("cpu ms/MB (ticks)", []).append(per_mb(r["cpu_ticks"] * 10, r))
        if "user_ticks" in r:
            out.setdefault("user share of ticks", []).append(r["user_ticks"] / max(r["cpu_ticks"], 1))
        out.setdefault("cpu ms/MB (schedstat)", []).append(per_mb(r["run_ns"] / 1e6, r))
        out.setdefault("cpu ms a session (schedstat)", []).append(r["run_ns"] / 1e6)
        out.setdefault("session s", []).append(r["session"]["ms"] / 1000)
        out.setdefault("switches/MB", []).append(per_mb(r["voluntary"] + r["involuntary"], r))
        out.setdefault("HWM rise MB", []).append(r["hwm_rise_kb"] / 1024)
        # The host's InDatagrams misses what the browser's socket dropped: read only where the server lost none.
        if not p or p["lost"] == 0:
            out.setdefault("datagrams in/MB", []).append(per_mb(acks, r))
        out.setdefault("frames", []).append(r["session"]["frames"])
        out.setdefault("MB delivered", []).append(r["session"]["bytes"] / 1e6)
        if p:
            out.setdefault("datagrams out/MB", []).append(per_mb(p["datagrams_tx"], r))
            out.setdefault("sendmsg/MB", []).append(per_mb(p["sendmsg"], r))
            out.setdefault("segments/sendmsg", []).append(p["datagrams_tx"] / p["sendmsg"])
            out.setdefault("datagrams out/in", []).append(p["datagrams_tx"] / max(acks, 1))
            out.setdefault("lost", []).append(p["lost"])
    return out


def traced(rows):
    out = {}
    for r in rows:
        for name in SYSCALLS:
            out.setdefault(f"{name}/MB (strace)", []).append(per_mb(r["syscalls"].get(name, 0), r))
        out.setdefault("syscalls/MB (strace)", []).append(per_mb(sum(r["syscalls"].values()), r))
    return out


def main(path):
    rows = [json.loads(line) for line in open(path)]
    misses = [r for r in rows if r["session"].get("failed") or r["session"].get("unique") not in (1, 50) or "error" in r["session"]]
    rows = [r for r in rows if r not in misses]
    print(f"rows {len(rows)}, misses {len(misses)}: {[(m['series'], m['round'], m['arm'], m['mode']) for m in misses]}")
    for series in dict.fromkeys(r["series"] for r in rows):
        table = {}
        arms_here = list(dict.fromkeys(r["arm"] for r in rows))
        for arm in arms_here:
            mine = [r for r in rows if r["series"] == series and r["arm"] == arm]
            for mode, fn in (("plain", plain), ("traced", traced)):
                for k, v in fn([r for r in mine if r["mode"] == mode]).items():
                    table.setdefault(k, {})[arm] = (statistics.median(v), min(v), max(v), len(v))
        head = " | ".join(f"{a} median (min–max, n)" for a in arms_here)
        print(f"\n{series}\n| count | {head} | WT ÷ WS |\n| --- |{' --- |' * len(arms_here)} --- |")
        for k, arms in table.items():
            cell = lambda a: "—" if a not in arms else f"{arms[a][0]:.4g} ({arms[a][1]:.4g}–{arms[a][2]:.4g}, {arms[a][3]})"
            ratio = f"{arms['WT'][0] / arms['WS'][0]:.3g}" if "WT" in arms and "WS" in arms and arms["WS"][0] else "—"
            print(f"| {k} | {' | '.join(cell(a) for a in arms_here)} | {ratio} |")


if __name__ == "__main__":
    main(sys.argv[1])
