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


def ask_run(sa=1.0, sb=1.0, aa=1.0, sf=1.0, k1=1.0, k4=1.0):
    """§8.2's cells: C3 with W at 1000 ms, WW at `aa` × W, Sa and Sb at their factors × W (ask, fill and frame 0); C4 with
    W at 1000 ms, Sf at `sf` × W, K1 at `k1` × Sf, K4 at `k4` × Sf, g4 equal to Sf."""
    lines = []
    for r in ROUNDS:
        w = 1000 * (1 + 0.003 * ((r % 5) - 2))
        c3 = lambda k: {"C3ask": {"ms": w * k / 3}, "C3fill": {"ms": w * k, "frame0Ms": w * k / 4}}
        lines += [{"round": r, "cell": "C3", "arm": a, **c3(k)} for a, k in (("W", 1), ("WW", aa), ("Sa", sa), ("Sb", sb))]
        c4 = lambda k: {"C4": {"ms": w * k, "frame0Ms": w * k / 4}}
        lines += [{"round": r, "cell": "C4", "arm": a, **c4(k)} for a, k in (("W", 1), ("Sf", sf), ("K1", sf * k1), ("K4", sf * k4), ("g4", sf))]
    return h3_read.read_run(h3_read.rows([f"h3 {json.dumps(x)}" for x in lines]))


def test_ask_cells_against_w():
    """C3's S-abort and S-beside are each read against W of the same round, ask, fill and frame 0 apart."""
    r = ask_run(sa=1.3, sb=0.9)
    assert r["C3 ask Sa÷W"]["verdict"] == "S worse" and abs(r["C3 ask Sa÷W"]["median"] - 0.3) < 1e-9, r["C3 ask Sa÷W"]
    assert r["C3 fill Sb÷W"]["verdict"] == "S better" and r["C3 frame 0 Sb÷W"]["verdict"] == "S better"
    assert "C2r" not in r and "C0" not in r


def test_levers_against_sf_in_the_round():
    """M1: K1, K4 and g4 are read against Sf of the same round, not W: Sf 10 % under W leaves K4 = Sf a tie, K1 = 1.3 × Sf worse
    by 30 %; Sf itself is read against the clean W."""
    r = ask_run(sf=0.9, k1=1.3)
    assert r["C4 fill K4÷Sf"]["verdict"] == "tie" and r["C4 fill g4÷Sf"]["verdict"] == "tie", r["C4 fill K4÷Sf"]
    assert r["C4 fill K1÷Sf"]["verdict"] == "S worse" and abs(r["C4 fill K1÷Sf"]["median"] - 0.3) < 1e-9
    assert r["C4 fill Sf÷W"]["verdict"] == "S better" and abs(r["C4 frame 0 K1÷W"]["median"] - (0.9 * 1.3 - 1)) < 1e-9


def test_levers_floor_from_c3():
    """C4 has no WW: its floor is C3's A/A of the same reading, so a 4 % A/A gap makes a 3 % lever difference a tie."""
    r = ask_run(aa=1.04, k4=1.03)
    assert r["C4 fill K4÷Sf"]["m"] > 0.039 and r["C4 fill K4÷Sf"]["verdict"] == "tie", r["C4 fill K4÷Sf"]
    assert ask_run(k4=1.03)["C4 fill K4÷Sf"]["verdict"] == "S worse"


def tcp_run(ws=1.0, h2=1.0, aa=1.0, aa_c2a=1.0, aa_c1f=1.0):
    """§8.2's TCP ways: T0, T1, T2 with W at 1000 ms, WW at `aa` × W (its C2a at `aa_c2a`, its C1f at `aa_c1f` × W), WS and H2
    at their factors × W on every reading, C2a5 included."""
    keys = {"T0": ("C0",), "T1": ("C1f", "C1x"), "T2": ("C2r", "C2a", "C2a5")}
    lines = []
    for r in ROUNDS:
        w = 1000 * (1 + 0.003 * ((r % 5) - 2))
        for cell, ks in keys.items():
            for arm, k in (("W", 1), ("WW", aa), ("WS", ws), ("H2", h2)):
                if arm == "WW" and cell == "T0":
                    continue
                f = lambda x: {"C2a": aa_c2a, "C1f": aa_c1f}.get(x, k) if arm == "WW" else k
                lines.append({"round": r, "cell": cell, "arm": arm, **{x: {"ms": w * f(x), "frame0Ms": w * f(x) / 4} for x in ks}})
    return h3_read.read_run(h3_read.rows([f"h3 {json.dumps(x)}" for x in lines]))


def test_tcp_ways_against_w():
    """WS and H2 are each read against W of the same round on every reading, the 5 s ask (C2a5) included; §8.1's names stay
    unread, so no HTTP/3 answer is drawn from them."""
    r = tcp_run(ws=1.0, h2=1.5)
    for reading in ("T0 C0", "T1 C1f", "T1 C1x", "T2 C2r", "T2 C2r frame 0", "T2 C2a", "T2 C2a5"):
        assert r[f"{reading} WS÷W"]["verdict"] == "tie", (reading, r[f"{reading} WS÷W"])
        assert r[f"{reading} H2÷W"]["verdict"] == "S worse" and abs(r[f"{reading} H2÷W"]["median"] - 0.5) < 1e-9, reading
    assert "C2r" not in r and "C0" not in r


def test_tcp_ways_floors():
    """C1f's floor is T1's own A/A; C2a5's the wider of T2's C2r and C2a A/A, so a 5 % C2a A/A gap makes a 4 % C2a5 difference a
    tie while C2r keeps the 2 % floor."""
    r = tcp_run(ws=1.04, aa_c2a=1.05)
    assert r["T2 C2a5 WS÷W"]["m"] > 0.049 and r["T2 C2a5 WS÷W"]["verdict"] == "tie", r["T2 C2a5 WS÷W"]
    assert r["T2 C2r WS÷W"]["m"] == 0.02 and r["T2 C2r WS÷W"]["verdict"] == "S worse"
    r = tcp_run(ws=1.03, aa_c1f=1.04)
    assert r["T1 C1f WS÷W"]["m"] > 0.039 and r["T1 C1f WS÷W"]["verdict"] == "tie", r["T1 C1f WS÷W"]
    assert r["T1 C1x WS÷W"]["m"] == 0.02 and r["T1 C1x WS÷W"]["verdict"] == "S worse"
    r = tcp_run(ws=1.03, aa=1.04)
    assert r["T0 C0 WS÷W"]["m"] == r["T2 C2r WS÷W"]["m"] > 0.039


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print(f"ok {name}")
