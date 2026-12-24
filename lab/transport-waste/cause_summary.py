"""Each visit's asks during the fill in three segments, and its fill against the window: send-window-held.md §The cause.

    python3 -I lab/transport-waste/cause_summary.py lab/transport-waste/rows/cause-20M.jsonl ...
"""
import collections
import json
import statistics
import sys


def asks_on_wall(row):
    """Each ask's server row with its `ask written` wall time, and the offset putting `t_serve_us` on the wall clock."""
    rows = sorted(row["frames"], key=lambda f: f[1])
    once = [(wall, [f for f in rows if f[0] == frame]) for wall, frame, _, _ in row["asks_written"]]
    offset = statistics.median(wall - (fs[0][1] + fs[0][2]) / 1000 for wall, fs in once if len(fs) == 1)
    on_wall = lambda k: offset + (rows[k][1] + rows[k][2]) / 1000
    taken, matched = set(), []
    for wall, frame, cwnd, rtt in row["asks_written"]:
        k = min((k for k, f in enumerate(rows) if f[0] == frame and k not in taken), key=lambda k: abs(wall - on_wall(k)))
        taken.add(k)
        matched.append((wall, cwnd, rtt, rows[k]))
    return rows, taken, matched, offset


def visit(row):
    s = row["session"]
    rows, taken, matched, offset = asks_on_wall(row)
    end = lambda f: offset + (f[1] + f[2] + f[3]) / 1000
    fills = [f for k, f in enumerate(rows) if k not in taken and offset + f[1] / 1000 >= s["fill_wall"]]
    out = {"arm": row["arm"], "round": row["round"], "mem_mb": row["hwm_rise_kb"] / 1024, "fill_s": s["fill_ms"] / 1000}
    asks, n = [], len(s["fill_asks"])
    samples = [p for p in row["path_samples"] if not p[5]]
    for (i, sent, got), (wall, cwnd, rtt, f) in zip(s["asked"][-n:], matched[-n:]):
        assert f[0] == i, (f[0], i)
        admitted = wall + f[3] / 1000
        asks.append({
            "wait": got - sent, "queue": wall - sent, "admit": f[3] / 1000, "wire": got - admitted,
            "cwnd_mb": cwnd / 1e6, "rtt_ms": rtt / 1000,
            "fills_handed": sum(sent <= end(g) <= got for g in fills),
            "fills_arrived": sum(sent < t < got and j != i for j, t in s["arrived"]),
            "net_mb": delivered(samples, sent, got),
        })
    out["far"] = max(asks, key=lambda a: a["wait"])
    path = [p for p in row["path_samples"] if not p[5] and s["fill_wall"] <= p[0] <= s["fill_wall"] + s["fill_ms"]]
    if len(path) > 1:
        out["cwnd_peak_mb"] = max(p[1] for p in path) / 1e6
        out["cwnd_med_mb"] = statistics.median(p[1] for p in path) / 1e6
        sent, lost = path[-1][4] - path[0][4], path[-1][3] - path[0][3]
        out["loss"] = lost / sent if sent else 0
        out["pkts_per_s"] = sent / ((path[-1][0] - path[0][0]) / 1000)
        out["fill_mbit_s"] = delivered(path, path[0][0], path[-1][0]) * 8 / ((path[-1][0] - path[0][0]) / 1000)
    out["fill_write_s"] = sum(f[3] for f in fills) / 1e6
    last = row["path_samples"][-1]
    out["wire_net_mb"] = (last[6] - last[7]) / 1e6
    served = collections.Counter(f[0] for f in rows)
    out["served_twice"] = sum(n > 1 for n in served.values())
    out["twice_mb"] = out["served_twice"] * s["bytes"] / s["frames"] / 1e6
    far_sent = s["asked"][-n:][asks.index(out["far"])][1]
    before = [p[1] for p in samples if far_sent - 3000 <= p[0] <= far_sent]
    out["far_cwnd_3s_mb"] = (min(before) / 1e6, max(before) / 1e6) if before else (float("nan"),) * 2
    return out


def delivered(samples, a, b):
    """MB sent and not declared lost between wall times a and b, from the path samples around them."""
    w = [p for p in samples if a <= p[0] <= b]
    if len(w) < 2:
        return float("nan")
    rate = ((w[-1][6] - w[-1][7]) - (w[0][6] - w[0][7])) / (w[-1][0] - w[0][0])
    return rate * (b - a) / 1e6


def med(xs):
    return statistics.median(xs) if xs else float("nan")


for name in sys.argv[1:]:
    visits = [visit(json.loads(line)) for line in open(name)]
    print(f"== {name}")
    for v in sorted(visits, key=lambda v: (v["arm"], v["round"])):
        a = v["far"]
        print(f"{v['arm']:6} r{v['round']} mem {v['mem_mb']:5.1f} fill {v['fill_s']:6.2f}s fill_write {v['fill_write_s']:6.2f}s "
              f"cwnd med/peak {v.get('cwnd_med_mb', 0):5.2f}/{v.get('cwnd_peak_mb', 0):5.2f} loss {v.get('loss', 0):.2f} pkt/s {v.get('pkts_per_s', 0):6.0f} | "
              f"far {a['wait']:6.0f} = queue {a['queue']:6.0f} + admit {a['admit']:6.0f} + wire {a['wire']:6.0f} ms; "
              f"cwnd {a['cwnd_mb']:.2f} rtt {a['rtt_ms']:.0f}; fills handed {a['fills_handed']} arrived {a['fills_arrived']}, {a['net_mb']:.1f} MB delivered; "
              f"cwnd 3 s before {v['far_cwnd_3s_mb'][0]:.2f}-{v['far_cwnd_3s_mb'][1]:.2f}; "
              f"on the wire {v['wire_net_mb']:.2f} MB not lost, {v['served_twice']} frames served twice ({v['twice_mb']:.1f} MB); "
              f"fill sent not lost {v.get('fill_mbit_s', 0):.2f} Mbit/s")
    for arm in sorted({v["arm"] for v in visits}):
        vs = [v for v in visits if v["arm"] == arm]
        seg = {k: med([v["far"][k] for v in vs]) for k in ("wait", "queue", "admit", "wire", "fills_arrived")}
        print(f"{arm:6} median: mem {med([v['mem_mb'] for v in vs]):.1f} fill {med([v['fill_s'] for v in vs]):.2f}s "
              f"fill_write {med([v['fill_write_s'] for v in vs]):.2f}s cwnd peak {med([v.get('cwnd_peak_mb', 0) for v in vs]):.2f} "
              f"loss {med([v.get('loss', 0) for v in vs]):.2f} wire {med([v['wire_net_mb'] for v in vs]):.2f} MB | far {seg['wait']:.0f} = {seg['queue']:.0f} + {seg['admit']:.0f} + {seg['wire']:.0f} ms, "
              f"fills arrived {seg['fills_arrived']:.0f}")
