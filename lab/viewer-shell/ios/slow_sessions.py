"""The server's slow path sessions: docs/app/evidence/scheme-check-stops-short.md §Slow sessions by the server's write times."""
import argparse, collections, json

RATE, SPAN_MS, TAIL = 0.3e6, 3000, 16e3


def sessions(path, since_ms):
    by = collections.defaultdict(list)
    for line in open(path):
        r = json.loads(line)
        if r["unix_ms"] - r["t_ms"] >= since_ms:
            by[r["session_id"]].append(r)
    return {k: sorted(v, key=lambda r: r["t_ms"]) for k, v in sorted(by.items())}


def slowest(samples):
    """The longest window over SPAN_MS under RATE bytes/s, from the first rise of sent_bytes to within TAIL of its last."""
    final = samples[-1]["sent_bytes"]
    if final - samples[0]["sent_bytes"] < TAIL:
        return None
    a = next(i for i, r in enumerate(samples) if r["sent_bytes"] > samples[0]["sent_bytes"]) - 1
    b = next(i for i, r in enumerate(samples) if r["sent_bytes"] >= final - TAIL)
    worst = None
    for i in range(a, b):
        j = next((j for j in range(i + 1, b + 1) if samples[j]["t_ms"] - samples[i]["t_ms"] > SPAN_MS), None)
        if j is None:
            break
        dt = samples[j]["t_ms"] - samples[i]["t_ms"]
        rate = (samples[j]["sent_bytes"] - samples[i]["sent_bytes"]) / dt * 1000
        if rate < RATE and (worst is None or rate < worst[1]):
            worst = (dt, rate, samples[i], samples[j])
    return worst


def describe(sid, s, w):
    gaps = sorted(b["t_ms"] - a["t_ms"] for a, b in zip(s, s[1:]))
    line = (f"session {sid} start {(s[0]['unix_ms'] - s[0]['t_ms']) / 1000:.3f} span {(s[-1]['t_ms'] - s[0]['t_ms']) / 1000:.1f} s"
            f" sent {s[-1]['sent_bytes'] / 1e6:.2f} MB gaps median {gaps[len(gaps) // 2] if gaps else 0} ms")
    if w:
        dt, rate, i, j = w
        inside = [b["t_ms"] - a["t_ms"] for a, b in zip(s, s[1:]) if i["t_ms"] <= a["t_ms"] < j["t_ms"]]
        line += (f" SLOW {rate / 1e6:.2f} MB/s for {dt / 1000:.2f} s, unix {i['unix_ms'] / 1000:.3f} to {j['unix_ms'] / 1000:.3f},"
                 f" {i['sent_bytes'] / 1e6:.2f} to {j['sent_bytes'] / 1e6:.2f} MB, gaps {inside} ms,"
                 f" cwnd {i['cwnd'] / 1e6:.2f} to {j['cwnd'] / 1e6:.2f} MB, rtt {i['rtt_us'] // 1000} to {j['rtt_us'] // 1000} ms,"
                 f" lost {j['lost_packets'] - i['lost_packets']}")
    return line


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path_jsonl")
    p.add_argument("--since", type=float, default=0, help="unix seconds: sessions started from then")
    p.add_argument("--count", action="store_true", help="print only the number of slow sessions")
    a = p.parse_args()
    found = [(sid, s, slowest(s)) for sid, s in sessions(a.path_jsonl, a.since * 1000).items()]
    if a.count:
        print(sum(1 for _, _, w in found if w))
    else:
        for sid, s, w in found:
            print(describe(sid, s, w))


if __name__ == "__main__":
    main()
