#!/usr/bin/env python3
"""phone_play.py's reading of cells P, F and M (docs/design/us-element.md §6) on made-up opens."""
import sys

import phone_play

failures = []


def check(ok, claim):
    print(f"{'PASS' if ok else 'FAIL'} {claim}")
    if not ok:
        failures.append(claim)


def marks(cpu_renderer, seconds=10.0, peak=120_000, start=100_000, after=105_000):
    return dict(start=dict(pssKb=start), end=dict(cpuS={"renderer/main": cpu_renderer, "gpu/viz": 0.5}, seconds=seconds, peakPssKb=peak),
                after=dict(afterCollectionPssKb=after, collected=True))


def p_open(seq, dropped=0, total=67, loops_ms=2000.0, form="E420", path="none named"):
    return dict(seq=seq, round=seq, form=form, arm="E", path=path, decoders=[], dropped=dropped, total=total, loopsMs=loops_ms,
                gaps=dict(count=0, largest=0), marks=marks(0.4))


def f_round(r, e, w, w2=None, e2=None):
    rows = []
    for k, (arm, ms) in enumerate((("E", e), ("W", w), ("W", w if w2 is None else w2), ("E", e if e2 is None else e2))):
        rows.append(dict(seq=4 * r + k, round=r, arm=arm, firstMs=ms, periodMs=16.7, path="none named", decoders=[],
                         **({"callbackMs": ms - 1, "presentationMs": ms - 5} if arm == "E" else {})))
    return rows


def m_round(r, e, w, e2=None, w2=None, s=5.0):
    """One round of cell M in the order E W S S W E, renderer CPU seconds a run; 320 frames shown, so 1 s is 3.125 ms a frame."""
    cpu = dict(E=[e, e if e2 is None else e2], W=[w, w if w2 is None else w2], S=[s, s])
    rows = []
    for k, arm in enumerate("EWSSWE"):
        config = {"W": dict(hardwareAcceleration="prefer-hardware"), "S": dict(hardwareAcceleration="prefer-software")}.get(arm)
        rows.append(dict(seq=6 * r + k, round=r, arm=arm, shown=320, path="none named", decoders=[], marks=marks(cpu[arm].pop(0)),
                         **({"config": config} if config else {})))
    return rows


def main():
    """Claims, each a reading the protocol fixes."""
    p = phone_play.cell_p([p_open(i) for i in range(10)], 21)["E420"]
    check(p["withoutDrops"] == 10 and p["verdict"]["withoutDroppedFrames"], "ten clean opens read without dropped frames")
    one = [p_open(0, dropped=1)] + [p_open(i) for i in range(1, 10)]
    check(phone_play.cell_p(one, 21)["E420"]["verdict"]["withoutDroppedFrames"], "one open with a drop in ten still passes (9 of 10)")
    two = [p_open(0, dropped=1), p_open(1, total=62)] + [p_open(i) for i in range(2, 10)]
    p = phone_play.cell_p(two, 21)["E420"]
    check(p["withoutDrops"] == 8 and not p["verdict"]["withoutDroppedFrames"],
          "a drop and a short total (62 of 63 played) each count; 8 of 10 fails")
    slow = phone_play.cell_p([p_open(0, loops_ms=2220.0), p_open(1, loops_ms=None)], 21)["E420"]
    check(slow["stalls"] == 2 and slow["withoutDrops"] == 0, "three loops over 63/32 s + 0.25 s, or never ending, are stalls")
    hw = phone_play.cell_p([p_open(0, path="hardware"), p_open(1, path="software")], 21)["E420"]
    check(not hw["verdict"]["hardware"], "an open on a software decoder keeps the form from reading hardware")
    check(phone_play.cell_p([p_open(0, dropped=7)], 21)["E420"]["opensDetail"][0]["cpuMsPerFrame"]["renderer/main"] == round(400 / 60, 3),
          "CPU is quoted as ms a frame shown: the total less the dropped")

    f = phone_play.cell_f(f_round(0, 30, 20, 21) + f_round(1, 31, 20, 22))
    check(f["eMinusW"]["median"] == 9.8 and f["aaSpreadMs"] == 2, "E - W pairs each arm's two opens; the A/A spread is the largest |W - W|")
    check(f["verdict"].startswith("E later") and "display period" in f["verdict"], "9.8 ms over a 2 ms spread reads E later, inside a period")
    check(phone_play.cell_f(f_round(0, 21, 20, 23))["verdict"].startswith("a tie"), "a difference inside the A/A spread is a tie")
    check(phone_play.cell_f(f_round(0, 10, 40, 41))["verdict"].startswith("W later"), "a negative difference reads W later")
    check(phone_play.cell_f(f_round(0, 20, 20, 20.5, e2=40))["eMinusW"]["median"] == 9.8, "both E opens of a round enter its difference")

    m, paired = phone_play.cell_m(m_round(0, 2.0, 3.0) + m_round(1, 2.1, 3.2), lambda r: r["shown"])
    d = paired["E - W"]["renderer"]
    check(round(d["msPerFrame"]["median"], 1) == -3.3 and d["reading"] == "E lower", "the renderer's ms a frame, E - W paired a round, reads E lower")
    sw = paired["S - W"]["renderer"]
    check(sw["msPerFrame"]["median"] == 5.938 and sw["reading"] == "W lower", f"S - W paired the same way reads W lower ({sw})")
    se = paired["S - E"]
    check(se["gpu"]["msPerFrame"]["median"] == 0 and se["total"]["msPerFrame"]["median"] == se["renderer"]["msPerFrame"]["median"] == 9.219,
          "the GPU's difference beside the renderer's, the total their sum")
    check(m["E"]["pssPeakMiB"]["median"] == 19.5 and m["E"]["pssAfterMiB"]["median"] == 4.9, "PSS growth over the run's start, at the peak and after collection")
    tie = phone_play.cell_m(m_round(0, 2.0, 2.2, e2=3.0), lambda r: r["shown"])[1]["E - W"]["renderer"]
    check(tie["reading"].startswith("a tie"), "a difference inside E's A/A spread is a tie")
    tie = phone_play.cell_m(m_round(0, 2.0, 2.2, w2=3.0), lambda r: r["shown"])[1]["E - W"]["renderer"]
    check(tie["reading"].startswith("a tie"), "a difference inside W's A/A spread is a tie")
    check(m["S"]["accelerations"] == ["prefer-software"] and m["W"]["accelerations"] == ["prefer-hardware"] and m["E"]["accelerations"] == [],
          "each decoded arm's preference read from its rows, the element none")
    order = [[o["arm"] for o in phone_play.opens("M", 3, 90, None) if o["round"] == r] for r in range(3)]
    check(order == [list("EWSSWE"), list("WSEESW"), list("SEWWES")], f"cell M: each arm twice a round, mirrored, the first arm rotated a round ({order})")
    check([o["arm"] for o in phone_play.opens("F", 1, 90, None)] == list("EWWE"), "cell F keeps E W W E")

    print(f"{len(failures)} failed" if failures else "all claims hold")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
