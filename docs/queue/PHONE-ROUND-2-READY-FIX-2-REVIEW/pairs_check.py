"""Independent check: round-2.md §The decision rule's text, encoded by this reviewer, against round_read.py's chosen()
and device(), on every phone x desktop state (verdict x cost) and the desktop absent; and the printed line."""
import io, itertools, sys
from unittest import mock
sys.path.insert(0, sys.argv[1])
import round_read as rr

V = ("worker", "page", "tie", "not decided")
WORKER_BOTH, WORKER_TARGET, WORKER_ONE, WORKER_R1, PAGE, PAGE_BOTH, NONE = (
    "the view worker, for both", "the view worker (the phone is the target)", "the view worker (better on one, worse on none)",
    "the view worker, by round 1's busy page", "the page view", "the page view, for both", "no decision")

def text(phone, desktop):
    pv, pc = phone
    if desktop is None:                       # step 5: "the table reads a missing desktop as a tie"
        dv, dc = "tie", False
    else:
        dv, dc = desktop
        if dv == "not decided": dv = "tie"    # "A desktop not decided reads as tie ... its costs counted"
    if pv == "tie" and pc: pv = "page"        # "A tie reads ... as page with a cost shown, else it stays a tie"
    if dv == "tie" and dc: dv = "page"
    if pv == "page": return PAGE_BOTH
    if pv == "not decided": return NONE
    return {("worker", "worker"): WORKER_BOTH, ("worker", "tie"): WORKER_BOTH, ("worker", "page"): WORKER_TARGET,
            ("tie", "worker"): WORKER_ONE, ("tie", "tie"): WORKER_R1, ("tie", "page"): PAGE}[(pv, dv)]

bad = n = 0
states = [(v, c) for v in V for c in (False, True)]
for p, d in itertools.product(states, states + [None]):
    r = lambda s: {"verdict": s[0], "costs": ["frame change idle"] if s[1] else []}
    code = rr.chosen(r(p), d and r(d))
    want = text(p, d)
    n += 1
    ok = code.startswith(want)
    bad += not ok
    print(("ok  " if ok else "BAD ") + f"phone {p[0]}{'+cost' if p[1] else ''} | desktop {('absent' if d is None else d[0] + ('+cost' if d[1] else ''))} -> {code}")
print(f"chosen against the text: {n} pairs, {bad} disagree")

# device(): the per-device bullets, every class of the three deciding measures and two guards
C = ("worker better", "page better", "tie", "not decided")
dbad = dn = 0
for cls in itertools.product(C, repeat=5):
    m = dict(zip(rr.DECIDING + rr.GUARDS, ({"class": c} for c in cls)))
    dec, gua = cls[:3], cls[3:]
    if "page better" in dec or "page better" in gua: want = "page"
    elif "worker better" in dec: want = "worker"
    elif all(c == "tie" for c in cls): want = "tie"
    else: want = "not decided"
    dn += 1; dbad += rr.device(m) != want
print(f"device against the bullets: {dn} class sets, {dbad} disagree")

# the printed line: "(the tie read as page)" exactly when chosen reads that device's verdict as page from a tie/not decided
pbad = pn = 0
for p, d in itertools.product(states, states):
    r = lambda s: {"cells": {}, "verdict": s[0], "costs": ["frame change idle"] if s[1] else []}
    with mock.patch.object(rr, "read", side_effect=[r(p), r(d)]), mock.patch.object(rr, "stores", return_value={}), \
            mock.patch.object(sys, "argv", ["round_read.py", "--phone", "p", "--desktop", "d"]), \
            mock.patch("sys.stdout", new_callable=io.StringIO) as out:
        rr.main()
    o = out.getvalue()
    for name, s, undecided in (("phone", p, "not decided"), ("desktop", d, "tie")):
        want = s[1] and s[0] in (("tie",) if name == "phone" else ("tie", "not decided"))
        pn += 1; pbad += (f"{name}, the worker costs more: frame change idle (the tie read as page)" in o) != want
print(f"printed mark: {pn} device reads, {pbad} disagree")
