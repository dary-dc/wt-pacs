import json, sys, re
for l in open(sys.argv[1]):
    r = json.loads(l); n = r["return"]["native"]; st = n["state"]; ep = st["connectedEpochMs"]
    ev = [(int(a), e) for a, e in (x.split(" ", 1) for x in n["events"])]
    pause = next(a for a, e in ev if e == "pause"); res = next(a for a, e in ev if e == "resume" and a > pause)
    notes = [(ep + t, w) for t, w in st["sessions"]]
    def view(w): return w.startswith("view dial") or w.startswith("view ended") or w == "shown" or w.startswith("hidden") or w.startswith("shown")
    H = [(round(t - pause), w) for t, w in notes if pause <= t < res and ("dial" in w)]
    A = [(round(t - res), w) for t, w in notes if res <= t < res + 30000 and ("dial" in w or w.startswith("shown") or w.startswith("hidden"))]
    print(r["round"], r["visit"], "away", round((res-pause)/1000,1), "held", r["before"]["native"]["state"]["held"], "->", st["held"], "/", st["count"])
    print("   hidden dial notes:", H)
    print("   return:", A[:8])
