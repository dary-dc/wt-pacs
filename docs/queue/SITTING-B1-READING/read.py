"""SITTING-B1-READING: the loss's timeline per valid cell-O open, from the committed rows and the driver's own functions.
Usage: python3 read.py <driver's lab/phone at 0863c6284> <rows-o.jsonl>. Every time in ms from the loss (the middle of Wi-Fi's
address removals, the driver's `loss_ms`), on the page's clock through the driver's `page_clock`."""
import json
import statistics
import sys

sys.path.insert(0, sys.argv[1])
import viewer_cells as v  # noqa: E402


def timeline(r):
    lo, hi = r["loss"]["hostMs"]
    host_less_open, join_ms, now_less_open = v.page_clock(r)
    loss = (lo + hi) / 2 - host_less_open  # the loss on the page's `openMs` clock
    before, _ = v.around_loss(r)
    polls = [p for p in r["polls"] if p.get("view") and p["view"].get("at") is not None]
    base = before["view"]["bytes"]
    rises, last = [], base
    for i, p in enumerate(polls):
        if p["view"]["bytes"] > last:
            prev = polls[i - 1]["view"]["at"] if i else None
            rises.append({"at": p["view"]["at"] - loss, "after": None if prev is None else prev - loss,
                          "frames": p["view"]["linkFrames"], "bytes": p["view"]["bytes"] - last})
            last = p["view"]["bytes"]
    first_breaks = {}
    for at, cause, detail, owed, wait in r["report"]["breaks"]:
        key = cause if cause != "type" else f"type {detail}"
        first_breaks.setdefault(key, []).append(at - loss)
    drain = [x for x in rises if x["at"] >= v.RESIDUE_DRAIN_S * 1000]
    past = [p for p in r["polls"] if p["hostMs"][0] >= hi + v.RESIDUE_DRAIN_S * 1000]
    rise = next(p for p in past if p["view"]["bytes"] > past[0]["view"]["bytes"])
    return {"arm": r["arm"], "err": (hi - lo) / 2 + join_ms, "rises": rises, "breaks": first_breaks,
            "first": rises[0] if rises else None, "next": drain[0] if drain else None,
            "sitting": rise["hostMs"][1] - (lo + hi) / 2}


def med(xs):
    xs = [x for x in xs if x is not None]
    return f"{statistics.median(xs):.0f} ({min(xs):.0f}–{max(xs):.0f}), n={len(xs)}" if xs else "none"


rows = [json.loads(line) for line in open(sys.argv[2])]
opens = [r for r in rows if r.get("cell") == "O" and v.void(r) is None]
for arm in ("nearby", "on-demand"):
    ts = [timeline(r) for r in opens if r["arm"] == arm]
    print(f"== {arm}: {len(ts)} valid")
    for t in ts:
        b = t["breaks"]
        print(f"  err ±{t['err']:.0f}  rises " + " ".join(f"{x['at']:.0f}(>{x['after']:.0f},f{x['frames']})" for x in t["rises"][:4])
              + "  breaks " + " ".join(f"{k}:{','.join(f'{a:.0f}' for a in vs)}" for k, vs in b.items()))
    pick = lambda f: [f(t) for t in ts]  # noqa: E731
    one = lambda t, k: (t["breaks"].get(k) or [None])[0]  # noqa: E731
    print("  first rise (poll that read it)", med(pick(lambda t: t["first"] and t["first"]["at"])))
    print("  next rise past 0.2 s (poll that read it)", med(pick(lambda t: t["next"] and t["next"]["at"])))
    print("  next rise, the poll before it", med(pick(lambda t: t["next"] and t["next"]["after"])))
    print("  old session closed (first `closed`)", med(pick(lambda t: one(t, "closed"))))
    print("  page offline", med(pick(lambda t: one(t, "offline"))))
    print("  page online", med(pick(lambda t: one(t, "online"))))
    print("  page type cellular", med(pick(lambda t: one(t, "type cellular"))))
    print("  next rise less type cellular", med(pick(lambda t: t["next"] and one(t, "type cellular") is not None and t["next"]["at"] - one(t, "type cellular"))))
    print("  first rise less closed", med(pick(lambda t: t["first"] and one(t, "closed") is not None and t["first"]["at"] - one(t, "closed"))))
    print("  first rise's poll-before less closed", med(pick(lambda t: t["first"] and t["first"]["after"] is not None and one(t, "closed") is not None and t["first"]["after"] - one(t, "closed"))))
    print("  loss error ±", med(pick(lambda t: t["err"])))
    firsts = [t for t in ts if t["first"]]
    print("  first rise read no later than the old session's end (`closed`/`silent`) break:",
          sum(1 for t in firsts if t["first"]["at"] <= min(t["breaks"].get("closed", [1e9])[0], t["breaks"].get("silent", [1e9])[0])), "of", len(firsts))
    print("  first rise read before the page's `online`:", sum(1 for t in firsts if t["first"]["at"] < one(t, "online")), "of", len(firsts))
    print("  next rise read after the old session's end break:",
          sum(1 for t in ts if t["next"]["after"] >= min(t["breaks"].get("closed", [1e9])[0], t["breaks"].get("silent", [1e9])[0])), "of", len(ts))
    print("  next rise read after the page's `type cellular`:", sum(1 for t in ts if t["next"]["after"] >= one(t, "type cellular")), "of", len(ts))
    print("  next rise less the old session's end break:",
          med(pick(lambda t: t["next"]["at"] - min(t["breaks"].get("closed", [1e9])[0], t["breaks"].get("silent", [1e9])[0]))))
    print("  sessions ended silent (no `closed` before the next rise):", [round(t["breaks"]["silent"][0]) for t in ts if "silent" in t["breaks"]])
    print("  the sitting's figure (the poll's return less the loss's middle, host clock):", med(pick(lambda t: t["sitting"])))
