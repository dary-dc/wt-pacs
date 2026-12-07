"""Review check: energy.py's verdicts per seed, combined as §24.4 rules (both readings agree, else undecided),
and with a per-sample current noise wider than the gauge's 1.5 mA (a bursty load sampled once a second, assumed)."""
import sys, io, contextlib, tempfile, json
from collections import Counter
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import energy
arms = {"prefer-hardware": "x", "prefer-software": "y"}
print("delta_mw load_sd noise_ma | counter | current | combined")
for noise in (1.5, 30, 100):
  for delta in (0, 50, 100, 200):
    for load in (0.01, 0.03):
      c = {m: Counter() for m in ("counterMw", "currentMw", "combined")}
      for seed in range(1, 21):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
          b = energy.Battery({"idle": 1000, "prefer-hardware": 1000, "prefer-software": 1000 + delta}, 1000, 10, False, seed, load, noise_ma=noise)
          energy.run(b, Path(d), arms, 6, 180, 30, 30)
          r = energy.read(Path(d), 50)
        v = {m: r["pairs"][f"{m} prefer-hardware - prefer-software"]["verdict"] for m in ("counterMw", "currentMw")}
        for m in v: c[m][v[m]] += 1
        c["combined"][v["counterMw"] if v["counterMw"] == v["currentMw"] else "undecided"] += 1
      f = lambda k: ", ".join(f"{n} {x}" for x, n in sorted(c[k].items()))
      print(f"{delta} {load} {noise} | {f('counterMw')} | {f('currentMw')} | {f('combined')}")
