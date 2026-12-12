"""Post-hoc (not the rule): C2a5 in absolute ms per arm, at 0 against 1, over adopt_read.py's own kept rounds; run from docs/queue/TCP-IDLE-ADOPT."""
import importlib.util, numpy as np
spec = importlib.util.spec_from_file_location("a", "adopt_read.py"); a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
rng = np.random.default_rng(3)
for n in ("clean", "clean2"):
    spans, _ = a.blocks(open(f"{n}-switch.log")); kept, _ = a.rounds(open(f"{n}-rows.txt"), spans)
    for arm in ("W", "WW", "WS", "H2"):
        x = {s: np.array([ar[arm]["C2a5"]["ms"] for v, ar in kept.values() if v == s and arm in ar and "ms" in ar[arm].get("C2a5", {})]) for s in "01"}
        e = np.median(x["0"]) / np.median(x["1"]) - 1
        b = [np.median(rng.choice(x["0"], len(x["0"]))) / np.median(rng.choice(x["1"], len(x["1"]))) - 1 for _ in range(10000)]
        print(n, arm, "C2a5 absolute E %+.1f%% [%+.1f, %+.1f] med0 %d med1 %d" % (100 * e, *np.percentile(b, [2.5, 97.5]) * 100, np.median(x["0"]), np.median(x["1"])))
