"""WINDOW-V1-KEPT-READ: each stage of the jumped frame's path, per arm, from kept-read.mjs's rows.

  python3 stages.py rows.jsonl [group-length]
Stages, ms from the slider's input (the page's clock and the workers' epoch stamps on one origin):
  want    the downloader has the new want
  ready   the jumped group's keyframe in hand (read back from the cache, or its last byte off the wire)
  key0    the keyframe's decode starts      last    the jumped frame's decode ends     shown   the page shows it
  chain   decode ms summed over the group's frames, keyframe to the jumped frame; per  chain / frames
  rivals  other groups' decodes running while the chain decoded (decoder-ms over the chain's span)
"""
import json, random, statistics as st, sys

rows = [json.loads(l) for l in open(sys.argv[1])]
G = int(sys.argv[2]) if len(sys.argv) > 2 else 8
out = {}
for r in rows:
    if r.get("error") or r.get("void") or "trace" not in r:
        continue
    t0 = r["origin"] + r["issuedAt"]
    target = max(x[2] for x in r["viewTrace"]) if r["viewTrace"] else None
    target = r["events"][-1]["i"] if r.get("events") else target
    key = target - target % G
    view = {x[2]: x[3] for x in r["viewTrace"]}
    chain = [view[i] for i in range(key, target + 1) if i in view]
    if len(chain) != target - key + 1:
        continue
    want = next((x[0] for x in r["trace"] if x[1] == "want" and x[0] >= t0 - 5), None)
    k = view[key]
    ready = k.get("cacheRead") or k["lastByte"]
    span = (k["decodeStart"], view[target]["decodeEnd"])
    rivals = sum(max(0, min(v["decodeEnd"], span[1]) - max(v["decodeStart"], span[0]))
                 for i, v in view.items() if not key <= i <= target and v.get("decodeStart"))
    c = sum(v["decodeEnd"] - v["decodeStart"] for v in chain)
    s = dict(jump=r["jumpMs"], want=want - t0, ready=ready - t0, key0=k["decodeStart"] - t0,
             last=view[target]["decodeEnd"] - t0, shown=r["jumpMs"], chain=c, per=c / len(chain), rivals=rivals)
    s["paint"] = s["shown"] - s["last"]
    out.setdefault(r["label"], []).append(s)

def boot(a, b, n=2000):
    rs = sorted(st.median(random.choices(a, k=len(a))) / st.median(random.choices(b, k=len(b))) for _ in range(n))
    return rs[int(0.025 * n)], rs[int(0.975 * n)]

random.seed(1)
keys = ["jump", "want", "ready", "key0", "last", "paint", "chain", "per", "rivals"]
print(f"{sys.argv[1]}: median ms per stage (n kept per arm); jump as ratio to P [95 % bootstrap]")
print("arm  n " + " ".join(f"{k:>7}" for k in keys))
for arm in ["P", "AA", "V", "M", "H", "F"]:
    if arm not in out:
        continue
    v = out[arm]
    line = f"{arm:<3}{len(v):>3} " + " ".join(f"{st.median([x[k] for x in v]):7.1f}" for k in keys)
    if arm != "P" and "P" in out:
        a, b = [x["jump"] for x in v], [x["jump"] for x in out["P"]]
        lo, hi = boot(a, b)
        line += f"   x{st.median(a) / st.median(b):.3f} [{lo:.2f}-{hi:.2f}]"
    print(line)
