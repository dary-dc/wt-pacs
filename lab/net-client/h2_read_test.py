#!/usr/bin/env python3
"""lab/net-client/h2_read.py: checks go to the block that served them and none across a switch; K2's stall sums only the
gaps over half the RTT; each setup check voids what §8.1.1 says it voids and no more; H ÷ S is read in cubic blocks only;
a verdict holds only when every run gives it."""
import copy
import json
import tempfile
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h2_read  # noqa: E402

RTT = 100.0
BLOCK_MS = 100_000


def blocks(profiles, w_cubic="[--congestion cubic-restart]"):
    out, t = [], 1_000_000
    for i, profile in enumerate(profiles):
        kinds = ["cubic", "bbr", "stock", "stock", "bbr", "cubic"] if profile == "clean-40" else ["cubic", "bbr", "bbr", "cubic"]
        for b, kind in enumerate(kinds):
            out.append({"segment": i, "profile": profile, "block": b, "kind": kind, "start": t, "end": t + BLOCK_MS,
                        "w": ["[--congestion bbr]" if kind == "bbr" else w_cubic], "available": "reno cubic bbr"})
            t += BLOCK_MS + 30_000
    return out


def times(kind, arm, cell, profile, h_bbr=0.5, drift=None, w_bbr=1.0, s_stock=1.0):
    """A reading in ms: S 1 000, H 1.2 × S in cubic blocks and `h_bbr` × that in bbr blocks; W 0.9 × S, `w_bbr` × that in bbr
    blocks; S `s_stock` × itself in stock blocks; HH as H; every arm × `drift[kind]`, the link moving between block types."""
    s = 1000.0 * (s_stock if kind == "stock" else 1)
    h = 1000.0 * 1.2 * (h_bbr if kind == "bbr" else 1)
    w = 1000.0 * 0.9 * (w_bbr if kind == "bbr" else 1)
    return {"S": s, "H": h, "HH": h, "W": w}[arm] * (drift or {}).get(kind, 1)


def rows(block_list, h_bbr=0.5, h_connect=2.0, h_gap=1.0, drift=None, w_bbr=1.0, s_stock=1.0):
    """Two rounds a block, every K cell and arm, each check inside its block."""
    out, rnd = [], 1
    for b in block_list:
        for k in range(2):
            t0 = b["start"] + 5_000 + k * 40_000
            for cell, arms in (("K0", ["S", "H", "W"]), ("K1", ["W", "S", "H", "HH"]), ("K2", ["W", "S", "H"]), ("K3", ["W", "S", "H"])):
                for arm in arms:
                    ms = times(b["kind"], arm, cell, b["profile"], h_bbr, drift, w_bbr, s_stock)
                    if cell == "K0":
                        reading = {"K0dial": {"ms": 300}} if arm == "W" else {
                            "K0": {"ms": 200 + h_gap * RTT * (arm == "H"), "connectMs": RTT * (h_connect if arm == "H" else 1)}}
                    elif cell == "K2" and arm != "W":
                        hole = RTT if arm == "S" else 0.4 * RTT
                        arrived = [t for t in range(0, int(ms) + 1, 20) if not 100 < t < 100 + hole]
                        reading = {"K2": {"ms": ms, "frame0Ms": 10, "arrivals": arrived}}
                    else:
                        reading = {cell: {"ms": ms, "frame0Ms": ms / 10}}
                    out.append({"round": rnd, "cell": cell, "arm": arm, "t0": t0, "t1": t0 + 2_000, **reading})
            rnd += 1
    return out


def lines(row_list, settings):
    return [f"h3 settings {json.dumps(settings)}", json.dumps({"round": 0}) and 'h3 {"round": 0, "cell": "K1", "arm": "S", "t0": 0, "t1": 1}'] + \
        [f"h3 {json.dumps(r)}" for r in row_list]


SETTINGS = {"h2Session": {"initialWindow": 6291456, "recvWindow": 15728640}, "tcpRmem": "4096 131072 6291456",
            "series": {"dbt": "dbts_b1"}, "bytes": {"dbts_b1": 5_250_000, "mp4": 467_000}}  # K3 H at 35 Mbit/s in 1 200 ms


def job(block_list, cc_bbr="bbr", wmem=4194304, ssthresh=1, tls="TLSv1.3", drop=(30, 970)):
    ss = []
    for b in block_list:
        for t in range(b["start"], b["end"], 10_000):
            cc = cc_bbr if b["kind"] == "bbr" else "cubic"
            rtt = RTT + (100 if b["profile"] == "far-40" else 0)
            ss.append({"utc_ms": t, "sockets": [{"peer": "runner", "cc": cc, "rtt_ms": rtt + 5, "minrtt_ms": rtt}]})
    qdisc = f"qdisc netem 7a72: parent 7a71:1 limit 667 loss 3%\n Sent 100 bytes {drop[1]} pkt (dropped {drop[0]}, overlimits 0)\n"
    return {"blocks": block_list, "ss": ss, "qdisc": {i: qdisc for i in {b["segment"] for b in block_list}},
            "access": [f"1.0 runner HTTP/2.0 {tls} 200 1200 0.01 \"GET /h3/k0.bin\"", "1.1 runner HTTP/3.0 TLSv1.3 200 5 0.01 \"GET /\""],
            "default_cc": "cubic", "wmem": wmem, "ssthresh_save": ssthresh}


def run(profiles=("clean-40", "loss3-40"), settings=SETTINGS, **kw):
    b = blocks(profiles, **{k: kw.pop(k) for k in ("w_cubic",) if k in kw})
    job_kw = {k: kw.pop(k) for k in ("cc_bbr", "wmem", "ssthresh", "tls", "drop") if k in kw}
    return h2_read.read_run(job(b, **job_kw), lines(rows(b, **kw), settings), 1000)


def test_placed_drops_checks_across_a_switch():
    """A check inside a block, clear of its ends by the margin, takes the block; one across a switch or in the margin is dropped."""
    b = blocks(["loss1-40"])
    inside = {"round": 1, "t0": b[0]["start"] + 2000, "t1": b[0]["start"] + 9000}
    across = {"round": 2, "t0": b[0]["end"] - 500, "t1": b[1]["start"] + 500}
    margin = {"round": 3, "t0": b[1]["start"] + 200, "t1": b[1]["start"] + 3000}
    kept = h2_read.placed([inside, across, margin], b, 1000)
    assert [(r["round"], r["kind"], r["block"]) for r in kept] == [(1, "cubic", 0)]


def test_stall_sums_only_gaps_over_the_threshold():
    """Gaps of 10, 50, 5 and 135 ms against 40: 50 + 135."""
    assert h2_read.stall_ms([0, 10, 60, 65, 200], 40) == 185
    assert h2_read.stall_ms([0, 40, 80], 40) == 0


def test_drop_share_from_the_helper_show():
    assert h2_read.drop_share("qdisc netem 7a72: limit 667 loss 1%\n Sent 1 bytes 990 pkt (dropped 10, overlimits 0)\n") == 0.01
    assert h2_read.drop_share("qdisc prio 7a70: root\n Sent 1 bytes 5 pkt (dropped 0, overlimits 0)\n") is None


def test_clean_run_reads_h_over_s_in_cubic_blocks_only():
    """Every setup check passes; H ÷ S is H's cubic-block 1.2, not its bbr-block 0.6; the K2 stall is H's 0 against S's one RTT;
    H bbr ÷ cubic 0.5; S-stock ÷ S reads S ÷ W across stock and cubic blocks."""
    out = run()
    clean = out["segments"]["clean-40"]
    assert out["run"] == {} and clean["setup"] == {}, (out["run"], clean["setup"])
    r = clean["readings"]
    assert abs(r["K1 H÷S"]["median"] - 0.2) < 1e-9 and r["K1 H÷S"]["verdict"] == "H worse"
    assert abs(r["K1 H bbr÷cubic"]["median"] + 0.5) < 1e-9
    assert abs(r["K1 W bbr÷cubic"]["median"]) < 1e-9 and r["K1 W bbr÷cubic"]["verdict"] == "tie"
    assert abs(r["K1 S-stock÷S"]["median"]) < 1e-9
    assert r["K2 stall H÷S"]["median"] == -1 and r["K2 stall H÷S"]["verdict"] == "H better"
    assert abs(r["K0 H÷S"]["median"] - 0.5) < 1e-9


def test_bbr_over_cubic_takes_its_floor_from_s_own_bbr_over_cubic():
    """The link 30 % slower in bbr blocks for every arm: S's own bbr ÷ cubic is +0.30, so W's −10 % is a tie, not "better" under
    K1's H′ ÷ H floor of 2 %; with no drift the same −10 % is better."""
    r = run(drift={"bbr": 1.3}, w_bbr=0.9)["segments"]["clean-40"]["readings"]
    assert abs(r["K1 S bbr÷cubic (A/A)"]["median"] - 0.3) < 1e-9 and r["floor"] == h2_read.FLOOR
    assert abs(r["K1 W bbr÷cubic"]["median"] + 0.1) < 1e-9
    assert abs(r["K1 W bbr÷cubic"]["floor"] - 0.3) < 1e-9 and r["K1 W bbr÷cubic"]["verdict"] == "tie"
    assert run(w_bbr=0.9)["segments"]["clean-40"]["readings"]["K1 W bbr÷cubic"]["verdict"] == "W bbr better"


def test_stock_over_s_takes_its_floor_from_w_own_stock_over_cubic():
    """The link 30 % slower in stock blocks for every arm: W's own stock ÷ cubic is +0.30, so S-stock's +10 % against W is a tie;
    with no drift the same +10 % is worse."""
    r = run(drift={"stock": 1.3}, s_stock=1.1)["segments"]["clean-40"]["readings"]
    assert abs(r["K1 S-stock÷S"]["median"] - 0.1) < 1e-9
    assert abs(r["K1 S-stock÷S"]["floor"] - 0.3) < 1e-9 and r["K1 S-stock÷S"]["verdict"] == "tie"
    assert run(s_stock=1.1)["segments"]["clean-40"]["readings"]["K1 S-stock÷S"]["verdict"] == "S-stock worse"


def test_sc2_voids_a_segment_whose_h_connect_is_one_round_trip():
    """H's connect at 1 RTT (a round trip saved where none should be) fails SC2 and the segment gives no reading."""
    out = run(h_connect=1.0, h_gap=0.0)
    for seg in out["segments"].values():
        assert "SC2" in seg["setup"] and "readings" not in seg


def test_sc2_reads_each_side_against_its_own_count():
    """H's connect at 1 RTT fails SC2 by H's own band even when K0's H − S is one round trip; a gap of none fails by H − S."""
    assert "H's connect" in run(h_connect=1.0)["segments"]["clean-40"]["setup"]["SC2"]
    assert "H − S" in run(h_gap=0.0)["segments"]["clean-40"]["setup"]["SC2"]


def test_sc3_voids_a_segment_whose_bbr_blocks_showed_cubic():
    out = run(cc_bbr="cubic")
    assert "SC3" in out["segments"]["clean-40"]["setup"] and "readings" not in out["segments"]["clean-40"]


def test_sc3_voids_a_segment_whose_cubic_block_ran_w_without_its_flag():
    """A cubic block whose W ran the bare command (the release's default, bbr) fails SC3: W's flag is named in every block."""
    out = run(w_cubic="[]")
    assert "W's flag" in out["segments"]["clean-40"]["setup"]["SC3"] and "readings" not in out["segments"]["clean-40"]


def test_sc4_drop_share_outside_its_band_voids_the_loss_segment():
    out = run(drop=(1, 999))
    assert "SC4" in out["segments"]["loss3-40"]["setup"] and "readings" not in out["segments"]["loss3-40"]
    assert "readings" in out["segments"]["clean-40"]


def test_sc5_voids_every_bbr_reading_of_the_run_and_nothing_else():
    """H bbr ÷ cubic 0.9 in loss3-40 is over 0.7: the run's bbr readings go, in clean-40 too; H ÷ S stays."""
    out = run(h_bbr=0.9)
    assert "SC5" in out["segments"]["loss3-40"]["setup"]
    for seg in out["segments"].values():
        r = seg["readings"]
        assert not [k for k in r if "bbr÷cubic" in k and "A/A" not in k], seg["profile"]
        assert "K1 H÷S" in r


def test_sc6_a_short_window_voids_h_k1_to_k3_and_keeps_w():
    """A host tcp_wmem under 2.6 MB voids H's K1-K3; K0 and W's bbr ÷ cubic stay."""
    r = run(wmem=1_000_000)["segments"]["clean-40"]["readings"]
    assert r["K1 H÷S"]["verdict"].startswith("void") and r["K3 H÷S"]["verdict"].startswith("void")
    assert r["K0 H÷S"]["verdict"] == "H worse" and "K1 W bbr÷cubic" in r and "K1 H bbr÷cubic" not in r


def test_sc6_ssthresh_saved_voids_h_k0_to_k2():
    r = run(ssthresh=0)["segments"]["clean-40"]["readings"]
    assert all(r[f"{n} H÷S"]["verdict"].startswith("void") for n in ("K0", "K1", "K2 last", "K2 stall"))
    assert "verdict" in r["K3 H÷S"] and not r["K3 H÷S"]["verdict"].startswith("void")


def test_sc1_an_h_request_off_tls13_voids_every_h_reading():
    out = run(tls="TLSv1.2")
    assert "SC1" in out["run"]
    assert all(v["verdict"].startswith("void") for k, v in out["segments"]["clean-40"]["readings"].items() if k.endswith("H÷S"))


def read_with(change, profiles=("clean-40", "loss3-40")):
    """One run whose rows `change` edits in place before they are read."""
    b = blocks(profiles)
    row_list = rows(b)
    change(row_list, b)
    return h2_read.read_run(job(b), lines(row_list, SETTINGS), 1000)["segments"]["clean-40"]["readings"]


def first(row_list, b, cell, arm, kind):
    """The first row of `cell` and `arm` in a clean-40 block of `kind`."""
    spans = [(x["start"], x["end"]) for x in b if x["profile"] == "clean-40" and x["kind"] == kind]
    return next(r for r in row_list if r["cell"] == cell and r["arm"] == arm and any(s <= r["t0"] < e for s, e in spans))


def test_a_check_past_90_s_is_void_and_one_at_90_s_is_not():
    """§8.1.1: a check past 90 s is void, its every field (K2's stall with its last); at 90 000 ms it is read."""
    got = [{"round": 1, "cell": "K2", "arm": "W", "kind": "cubic", "K2": {"ms": 90_000.0}},
           {"round": 2, "cell": "K2", "arm": "W", "kind": "cubic", "K2": {"ms": 90_001.0, "stallMs": 5.0}},
           {"round": 3, "cell": "K2", "arm": "W", "kind": "cubic", "K2": {"ms": 1_000.0, "stallMs": 5.0}}]
    assert h2_read.values(got, "K2", "W", "K2", "ms", ("cubic",)) == {1: 90_000.0, 2: None, 3: 1_000.0}
    assert h2_read.values(got, "K2", "W", "K2", "stallMs", ("cubic",)) == {2: None, 3: 5.0}


def test_more_than_an_eighth_of_an_arms_rounds_void_leaves_no_verdict():
    """§8.1: 2 of 16 rounds void keeps the verdict, 3 of 16 has none; a round without the reading is not a void."""
    def arm(void):
        return [{"round": i, "cell": "K1", "arm": "H", "kind": "cubic", **({"void": "x"} if i < void else {"K1": {"ms": 1.0}})}
                for i in range(16)] + [{"round": 99, "cell": "K1", "arm": "H", "kind": "cubic", "K2": {"ms": 1.0}}]
    assert not h2_read.too_void(arm(2), "K1", ("H",), "K1", "ms", ("cubic",))
    assert h2_read.too_void(arm(3), "K1", ("H",), "K1", "ms", ("cubic",))


def test_void_share_takes_the_verdict_of_every_reading_the_arm_enters_and_no_other():
    """One of S's four K1 checks in clean-40's cubic blocks past 90 s: K1 H ÷ S and every K1 bbr ÷ cubic (each ÷ S) have no
    verdict, nor S-stock ÷ S, K2's keep theirs; one of W's in a bbr block void: K1 W bbr ÷ cubic has none, K1 H bbr ÷ cubic keeps its own."""
    def slow_s(row_list, b):
        first(row_list, b, "K1", "S", "cubic")["K1"]["ms"] = 95_000.0
    r = read_with(slow_s)
    assert r["K1 H÷S"]["verdict"] == r["K1 H bbr÷cubic"]["verdict"] == r["K1 W bbr÷cubic"]["verdict"] == h2_read.NO_VERDICT
    assert r["K1 S-stock÷S"]["verdict"] == h2_read.NO_VERDICT
    assert r["K2 last H÷S"]["verdict"] == "H worse"

    def void_w(row_list, b):
        first(row_list, b, "K1", "W", "bbr")["void"] = "FrameTimeoutError: no byte for 15000 ms"
    r = read_with(void_w)
    assert r["K1 W bbr÷cubic"]["verdict"] == h2_read.NO_VERDICT
    assert r["K1 H bbr÷cubic"]["verdict"] != h2_read.NO_VERDICT and r["K1 H÷S"]["verdict"] == "H worse"
    assert read_with(lambda row_list, b: None)["K1 W bbr÷cubic"]["verdict"] == "tie"


def test_a_verdict_holds_only_when_every_run_gives_it():
    one = run()
    two = copy.deepcopy(one)
    two["segments"]["clean-40"]["readings"]["K1 H÷S"]["verdict"] = "tie"
    held = h2_read.held([one, two])
    assert held["clean-40 K1 H÷S"] == "not decided" and held["clean-40 K3 H÷S"] == one["segments"]["clean-40"]["readings"]["K3 H÷S"]["verdict"]


def test_job_dir_reads_the_jobs_files():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "switch.jsonl").write_text(json.dumps(blocks(["loss1-40"])[0]) + "\n")
        (p / "seg-0-loss1-40-qdisc.txt").write_text("q")
        (p / "out.txt").write_text("kernel net.ipv4.tcp_wmem 4096 16384 4194304\nkernel net.ipv4.tcp_no_ssthresh_metrics_save 0\n")
        got = h2_read.job_dir(d)
        assert got["wmem"] == 4194304 and got["ssthresh_save"] == 0 and got["qdisc"] == {0: "q"} and len(got["blocks"]) == 1


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print(f"ok {name}")
