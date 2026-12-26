"""The jumped frame's line of time, each arm: docs/design/evidence/list-small-jump.md §2.

  python3 lab/want-message/jump_line.py rows.jsonl [--frame 599] [--visits] [--wire] [--ratio ARM/ARM ...]

ms after the gesture, medians over the counted visits (not void, no error): begun, opened, written, sent once, acked
(the server's stamps), read (the page's last byte), shown; then what was ahead of it: frames begun before it whose
last byte was sent once after it was written (`sent ahead`), frames it overtook, the relay's queued bytes at its begin,
the packets the relay dropped between its write and its read. `--wire`: every frame's last byte sent once to its read,
split by whether a drop burst met its time on the wire. `--ratio LR/A4`: the ratio of the two arms' median waits on
each link, with its 95 % interval from 20 000 resampled medians, seed 1.
"""
import json
import random
import statistics
import sys

STAMPS = ("o", "w", "s", "a")


def line(row, frame):
    t0 = row["stepAt"][0]
    after = lambda t: t >= t0 - 5
    begun = next((b for b in row["begins"] if b[1] == frame and after(b[0])), None)
    read = min((f["lastByte"] for f in row["landed"] if f["i"] == frame and f["lastByte"] and after(f["lastByte"])), default=None)
    if not begun or not read:
        return None
    first = {}
    for t, kind, i, *_ in row["stamps"]:
        if t >= begun[0] - 5 or i != frame:
            first.setdefault((kind, i), t)
    at = {k: first.get((k, frame)) for k in STAMPS}
    priority = next((s[3] for s in row["stamps"] if s[1] == "o" and s[2] == frame and s[0] >= begun[0] - 5), None)
    began = {}
    for b in row["begins"]:
        began.setdefault(b[1], b[0])
    sent = {}
    for t, kind, i, *_ in row["stamps"]:
        if kind == "s":
            sent.setdefault(i, []).append(t)
    before = [i for i, t in began.items() if t < begun[0] and i != frame]
    written = at["w"] or begun[0]
    ahead = sum(1 for i in before if any(written <= t <= (at["s"] or read) for t in sent.get(i, [])))
    landed = {}
    for f in row["landed"]:
        if f["lastByte"]:
            landed.setdefault(f["i"], f["lastByte"])
    overtaken = sum(1 for i in before if landed.get(i, 0) > read)
    dropped = sum(n for first, last, n, _ in row["drops"] if first <= read and last >= written)
    rel = lambda t: None if t is None else t - t0
    return {
        "wait": row["steps"][0], "begun": rel(begun[0]), "opened": rel(at["o"]), "written": rel(at["w"]),
        "sent": rel(at["s"]), "acked": rel(at["a"]), "read": rel(read), "unsent": begun[2], "cwnd": begun[3],
        "queued": begun[4] if len(begun) > 4 else None, "aheadSent": ahead, "overtaken": overtaken, "dropped": dropped, "priority": priority,
    }


def wire(rows):
    split = {}
    for r in rows:
        if r.get("void") or r.get("error") or not r.get("steps"):
            continue
        written, sent = {}, {}
        for t, kind, i, *_ in r["stamps"]:
            {"w": written, "s": sent}.get(kind, {}).setdefault(i, t)
        read = {}
        for f in r["landed"]:
            if f["lastByte"]:
                read.setdefault(f["i"], f["lastByte"])
        for i, t in sent.items():
            if i in read:
                met = any(first <= t + 5 and last >= written.get(i, t) - 5 for first, last, _, _ in r["drops"])
                split.setdefault((r["link"], r["arm"], met), []).append(read[i] - t)
    print("link arm met-a-drop n p10 p50 p90")
    for key, v in sorted(split.items()):
        v.sort()
        print(*key, len(v), *(v[int(p * (len(v) - 1))] for p in (0.1, 0.5, 0.9)))


def ratio(by, top, bottom):
    rng = random.Random(1)
    for link in sorted({k[0] for k in by}):
        a, b = ([x["wait"] for x in by.get((link, arm), [])] for arm in (top, bottom))
        if not a or not b:
            continue
        draws = sorted(statistics.median(rng.choices(a, k=len(a))) / statistics.median(rng.choices(b, k=len(b))) for _ in range(20000))
        print(f"{link} {top}/{bottom} {statistics.median(a) / statistics.median(b):.3f} ({draws[500]:.3f}-{draws[19499]:.3f}) n {len(a)} {len(b)}")


def main():
    args = sys.argv[1:]
    frame = int(args[args.index("--frame") + 1]) if "--frame" in args else 599
    rows = [json.loads(l) for l in open(args[0]) if l.strip()]
    if "--wire" in args:
        return wire(rows)
    by = {}
    voided = {}
    for r in rows:
        key = (r["link"], r["arm"])
        if r.get("void") or r.get("error") or not r.get("steps"):
            voided[key] = voided.get(key, 0) + 1
            continue
        got = line(r, frame)
        if got:
            by.setdefault(key, []).append(got)
            if "--visits" in args:
                print(*key, r["round"], " ".join(f"{k}={v}" for k, v in got.items()))
    cols = ["wait", "begun", "opened", "written", "sent", "acked", "read", "unsent", "cwnd", "queued", "aheadSent", "overtaken", "dropped"]
    print("link arm n void", *cols)
    for key in sorted(by):
        med = lambda c: (lambda v: round(statistics.median(v)) if v else None)([x[c] for x in by[key] if x[c] is not None])
        print(*key, len(by[key]), voided.get(key, 0), *[med(c) for c in cols])
    for k, arg in enumerate(args):
        if arg == "--ratio":
            for pair in args[k + 1:]:
                if pair.startswith("--"):
                    break
                ratio(by, *pair.split("/"))


if __name__ == "__main__":
    main()
