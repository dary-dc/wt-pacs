#!/usr/bin/env python3
"""hwclip.py's reading of protocol A (docs/design/us-element.md §5 on claude/us-element) on made-up rows and log lines."""
import copy
import sys

import hwclip

failures = []


def check(ok, claim):
    print(f"{'PASS' if ok else 'FAIL'} {claim}")
    if not ok:
        failures.append(claim)


def paced(out_ms, fed_ms=None):
    return dict(periodMs=31.25, fedMs=fed_ms or [0.0] * len(out_ms), outMs=out_ms)


def run(round_, k, acceleration, start, exact=True, late_ms=10.0, judged=True):
    frames = [dict(i=i, format="RGBA" if acceleration != "prefer-software" else "I420", ms=5.0 + i, chroma=0, judged=judged,
                   exact=exact if judged else None) for i in range(4)]
    return dict(clip="c", form="V", round=round_, run=k, acceleration=acceleration, wallStart=start, wallEnd=start + 900,
                frames=frames, paced=paced([10.0, late_ms, 10.0, 10.0]))


def rounds(n=2, **kw):
    order = ["prefer-hardware", "prefer-software", "prefer-software", "prefer-hardware"]
    return [run(r, k, a, 10_000 * r + 1000 * k, **kw) for r in range(n) for k, a in enumerate(order)]


def log(names_at):
    return [f"  {ms / 1000:.3f}  123  456 I CCodec  : setting up '{name}'" for ms, name in names_at]


def main():
    """Claims, each a reading the protocol fixes."""
    hw_log = log([(10_000 * r + 1000 * k + 100, "c2.qti.av1.decoder") for r in range(2) for k in (0, 3)]
                 + [(10_000 * r + 1000 * k + 100, "c2.android.av1.decoder") for r in range(2) for k in (1, 2)])
    v = hwclip.verdict(rounds(), hw_log)
    check(v["hardwareRounds"] == 2 and v["verdict"] == "yes", f"hardware named in both prefer-hardware runs, exact, on time: yes ({v['verdict']})")
    check(v["hardwareArm"]["decoders"] == ["c2.qti.av1.decoder"], "each run owns only the log lines inside its wall-clock span")

    mixed = hw_log + log([(3_100, "c2.android.av1.decoder")])
    check(hwclip.verdict(rounds(), mixed)["hardwareRounds"] == 1, "a software name in a prefer-hardware run makes its round not hardware")
    one = [line for line in hw_log if not line.strip().startswith("13.100")]
    check(hwclip.verdict(rounds(), one)["hardwareRounds"] == 1, "a prefer-hardware run that names no decoder makes its round not hardware")
    check(hwclip.verdict(rounds(), [])["verdict"] == "no hardware round", "no log, no hardware round")

    off = rounds()
    off[0]["frames"][2]["exact"] = False
    check(hwclip.verdict(off, hw_log)["verdict"].startswith("not exact: 1 of"), "one judged frame off: not exact, with the count")
    check(hwclip.verdict(rounds(judged=False), hw_log)["verdict"].startswith("unresolved"), "no frame judged: unresolved")

    slow = rounds(late_ms=62.6)
    v = hwclip.verdict(slow, hw_log)
    check(v["verdict"] == "exact but slow" and v["hardwareArm"]["late"] == 4, f"output past two periods is late ({v['hardwareArm']['late']} late)")
    on_time = hwclip.verdict(rounds(late_ms=62.5), hw_log)
    check(on_time["hardwareArm"]["late"] == 0, "output exactly at its due time is not late")
    first = rounds()
    for r in first:
        r["paced"]["outMs"][0] = 500.0
    check(hwclip.verdict(first, hw_log)["hardwareArm"]["late"] == 0, "the run's first frame is left out of the late count")
    fed = rounds()
    fed[0]["paced"]["fedMs"][1] = 31.3
    v = hwclip.verdict(fed, hw_log)
    check(v["hardwareArm"]["fedLate"] == 1 and v["hardwareArm"]["late"] == 1, "a frame fed more than a period late is late and counted apart")
    missing = rounds()
    missing[0]["paced"]["outMs"][2] = None
    check(hwclip.verdict(missing, hw_log)["hardwareArm"]["late"] == 1, "a frame never output is late")
    check(hwclip.verdict(rounds(), hw_log)["hardwareArm"]["paced"] == 2 * 2 * 3, "the n is the hardware runs' paced frames, after each run's first")

    v = hwclip.verdict(copy.deepcopy(rounds()), hw_log)["hardwareArm"]
    check(v["firstDecodeMs"]["median"] == 5.0 and v["decodeMs"]["n"] == 4 * 3, "the first decode reported apart from the others")
    chroma = rounds()
    chroma[1]["frames"][0]["chroma"] = 3
    check(hwclip.verdict(chroma, hw_log)["software"]["largestChromaStep"] == 3, "chroma off mid-grey counted with its largest step")
    print(f"hwclip: {'every claim holds' if not failures else f'{len(failures)} claims fail'}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
