#!/usr/bin/env python3
"""lab/net-client/h3_read.py: §8.1's rule as written: paired rounds, the warm-up dropped, the A/A floor, the void limit, a
verdict only when every run gives it, and the owner's answer from the delivery readings."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h3_read  # noqa: E402

ROUNDS = range(17)


def run(s=1.0, aa=1.0, voids=0, drops=0, warmup_s=None, wobble=0.003):
    """Rows of every cell: W at 1000 ms (±wobble), WW at `aa` × W, S at `s` × W; the first `voids` S rows void."""
    lines = []
    for r in ROUNDS:
        w = 1000 * (1 + wobble * ((r % 5) - 2))
        k = warmup_s if r == 0 and warmup_s else s
        for cell, sarms, keys in (("C2", ("Sr", "Sf"), ("C2r", "C2a", "C2f")), ("C1", ("Sf",), ("C1f", "C1x")), ("C0", ("S",), ("C0",))):
            wkeys = [x for x in keys if x != "C2f"]
            lines.append({"round": r, "cell": cell, "arm": "W", **{x: {"ms": w, "frame0Ms": w / 4} for x in wkeys}})
            lines.append({"round": r, "cell": cell, "arm": "WW", **{x: {"ms": w * aa, "frame0Ms": w * aa / 4} for x in wkeys}})
            for arm in sarms:
                row = {"round": r, "cell": cell, "arm": arm, "rcvbufErrors": 1 if 0 < r <= drops else 0}
                mine = ["C2f"] if arm == "Sf" and cell == "C2" else wkeys
                row.update({x: ({"void": "frame 3 off its hash"} if 0 < r <= voids else {"ms": w * k, "frame0Ms": w * k / 4}) for x in mine})
                lines.append(row)
    return h3_read.read_run(h3_read.rows([f"h3 {json.dumps(x)}" for x in lines] + ["h3 settings {}", "not a row"]))


def test_verdicts_by_the_floor():
    """Within ±2 % a tie, past it better or worse, by the interval's ends."""
    assert run(1.00)["C2r"]["verdict"] == "tie"
    assert run(0.95)["C2r"]["verdict"] == "S better"
    assert run(1.05)["C2r"]["verdict"] == "S worse"
    assert run(0.99)["C2r"]["verdict"] == "tie" and run(1.01)["C2r"]["verdict"] == "tie"
    r = run(1.05)["C2r"]
    assert abs(r["median"] - 0.05) < 1e-9 and r["lo"] <= r["median"] <= r["hi"], r


def test_straddling_the_floor_is_not_decided():
    """An interval crossing ±m decides nothing: a ratio wobbling around +2 %."""
    lines = []
    for r in ROUNDS:
        lines.append({"round": r, "cell": "C2", "arm": "W", "C2r": {"ms": 1000}})
        lines.append({"round": r, "cell": "C2", "arm": "Sr", "C2r": {"ms": 1000 * (1.02 + (0.01 if r % 2 else -0.01))}})
    assert h3_read.read_run(h3_read.rows([f"h3 {json.dumps(x)}" for x in lines]))["C2r"]["verdict"] == "not decided"


def test_aa_raises_the_floor():
    """An A/A gap of 4 % makes a 3 % difference a tie, and it sets the floor of the cells without WW (C0, C1x, C2a)."""
    r = run(1.03, aa=1.04)
    assert r["C2r"]["m"] > 0.039 and r["C2r"]["verdict"] == "tie", r["C2r"]
    assert r["C0"]["m"] == r["C2r"]["m"] and r["C2a"]["m"] == r["C2r"]["m"]
    assert run(1.03)["C2r"]["verdict"] == "S worse"


def test_warmup_dropped():
    """Round 0 enters nothing: a wild warm-up leaves the verdict and n as without it."""
    r = run(1.0, warmup_s=3.0)["C2r"]
    assert r["verdict"] == "tie" and r["n"] == 16, r


def test_void_limit():
    """Two void rounds of 16 keep a verdict; three take it away."""
    assert run(1.0, voids=2)["C2r"]["verdict"] == "tie"
    assert run(1.0, voids=3)["C2r"]["verdict"] == "no verdict (void rounds)"


def test_client_bound():
    """S's rounds with RcvbufErrors rising, more than W's, mark the reading client-bound; none, no mark."""
    assert run(1.0, drops=3)["C2r"].get("client_bound") and not run(1.0)["C2r"].get("client_bound")


def test_bootstrap_is_seeded():
    """The same rows give the same interval, the one seed 1 draws; another seed draws another."""
    seeds, made = [], h3_read.random.Random
    h3_read.random.Random = lambda *a: seeds.append(a) or made(*a)
    try:
        h3_read.interval([1.0, 1.1, 0.9])
    finally:
        h3_read.random.Random = made
    assert seeds == [(1,)], seeds
    assert run(1.01)["C2r"] == run(1.01)["C2r"]


def test_answer():
    """As well when every delivery reading ties or wins in every run (C2f standing for C2r); worse when one is worse in every
    run; a verdict one run gives and the other does not holds nothing."""
    assert h3_read.answer([run(1.0), run(0.95)]) == "not decided"
    assert h3_read.answer([run(1.0), run(1.0)]) == "does as well"
    assert h3_read.answer([run(1.05), run(1.05)]) == "does worse"
    assert h3_read.answer([run(1.05), run(1.0)]) == "not decided"
    worse_c2r = run(1.0)
    worse_c2r["C2r"]["verdict"] = "S worse"
    assert h3_read.answer([worse_c2r, worse_c2r]) == "does as well"
    worse_c2r["C2f"]["verdict"] = "S worse"
    assert h3_read.answer([worse_c2r, worse_c2r]) == "does worse"
    worse_c2r["C2r"]["verdict"] = "not decided"
    assert h3_read.answer([worse_c2r, worse_c2r]) == "does worse"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print(f"ok {name}")
