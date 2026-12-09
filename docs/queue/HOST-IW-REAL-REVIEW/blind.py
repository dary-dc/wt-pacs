"""Blind re-derivation of HOST-IW-REAL: runner job log + host switch log -> per-block paired B-A, AA-A, bootstrap."""
import json, re, sys, random, statistics as st
log, switch, margin = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1000
slots = [s for s in (json.loads(l) for l in open(switch) if l.strip()) if "start" in s]
checks, cur = [], None
for line in open(log):
    m = re.search(r"round=(\d+) arm=ts stamp t0=(\d+) t1=(\d+) rcvbuf_errors=(\d+) (\d+) exit=(\S+)", line)
    if m:
        cur = dict(round=int(m[1]), t0=int(m[2]), t1=int(m[3]), rb=(int(m[4]), int(m[5])), exit=m[6], jump=None, other=[])
        checks.append(cur); continue
    m = re.search(r"round=(\d+) arm=ts (.*)$", line)
    if m and cur and int(m[1]) == cur["round"]:
        body = m[2].strip()
        if body.startswith("jump "):
            try: cur["jump"] = json.loads(body[5:])
            except ValueError: cur["other"].append(body)
        else: cur["other"].append(body)
def slot_of(c):
    for s in slots:
        if c["t0"] >= s["start"] + margin and c["t1"] <= s["end"] - margin: return s
ok = lambda c: c["exit"] == "0" and c["jump"] and "firstShownMs" in c["jump"] and not c["jump"].get("error")
placed = [(c, slot_of(c)) for c in checks]
inslot = [(c, s) for c, s in placed if s]
fail_in = {}
for c, s in inslot:
    if not ok(c): fail_in[s["arm"]] = fail_in.get(s["arm"], 0) + 1
fails_all = sum(not ok(c) for c in checks)
rb_rise = sum(c["rb"][1] > c["rb"][0] for c, s in inslot)
print(f"checks {len(checks)} failed overall {fails_all}; placed {len(inslot)} (margin {margin} ms); failed in a slot {fail_in}; rcvbuf rising in slot {rb_rise}")
print("arms placed:", {a: sum(1 for c, s in inslot if s['arm'] == a and ok(c)) for a in ('A', 'AA', 'B')})
blocks = sorted({s["block"] for s in slots})
for key in ("firstShownMs", "fillMs"):
    per = {}
    for c, s in inslot:
        if ok(c): per.setdefault(s["block"], {}).setdefault(s["arm"], []).append(c["jump"][key])
    comp = [b for b in blocks if all(a in per.get(b, {}) for a in ("A", "AA", "B"))]
    med = {b: {a: st.median(per[b][a]) for a in ("A", "AA", "B")} for b in comp}
    ba = [(med[b]["B"] - med[b]["A"]) / med[b]["A"] for b in comp]
    aa = [(med[b]["AA"] - med[b]["A"]) / med[b]["A"] for b in comp]
    rng = random.Random(1)
    def ci(xs):
        bs = sorted(st.median([rng.choice(xs) for _ in xs]) for _ in range(10000))
        return bs[249], bs[9749]
    cb, ca = ci(ba), ci(aa)
    print(f"{key}: {len(comp)} complete blocks of {len(blocks)}; B-A median {100*st.median(ba):+.1f}% [{100*cb[0]:+.1f}, {100*cb[1]:+.1f}]; AA-A median {100*st.median(aa):+.1f}% [{100*ca[0]:+.1f}, {100*ca[1]:+.1f}]; |AA-A| bound {100*max(abs(ca[0]),abs(ca[1])):.1f}%")
    print("   per-block B-A %:", " ".join(f"{100*x:+.1f}" for x in ba))
    print("   A medians ms:", " ".join(f"{med[b]['A']:.0f}" for b in comp), "| B:", " ".join(f"{med[b]['B']:.0f}" for b in comp))
