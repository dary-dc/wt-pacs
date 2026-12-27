"""The review's own NB500 read of the round model: median and range of the share over 6 and 24 seeds, per rule."""
import importlib.util, statistics, sys

spec = importlib.util.spec_from_file_location("model", sys.argv[1])
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)
for n in (6, 24):
    med = {}
    for rule in ("cubic", "built", "A"):
        s = [model.shared(rule, seed, buf_s=0.96)["share %"] for seed in range(n)]
        med[rule] = statistics.median(s)
        print(n, rule, f"median {med[rule]:.1f} range {min(s):.1f}-{max(s):.1f}")
    print(n, "built - cubic", round(med["built"] - med["cubic"], 1))
