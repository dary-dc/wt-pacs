#!/usr/bin/env python3
"""lab/visit-report/jumps.py visits-*.log ...: of each visit's steps (schema 7 on), how many found their frame not held, in
the opening fill or after it, and the same of its jumps (any step of more than one frame, a fast wheel or slider step and a
wrap from last to first included), one TSV row a visit and a summary.
docs/adr/telemetry-in-production.md §8, `steps`"""
import statistics
import sys

from pauses import visits

HELD, IN_FILL, AFTER_FILL = 0, 1, 2


def counts(steps):
    """`{kind: [told, in fill, after fill, waits of the unheld]}` for `step` and `jump`; a jump moves more than one frame."""
    out = {kind: [0, 0, 0, []] for kind in ("step", "jump")}
    for k, (_, frame, wait, where) in enumerate(steps):
        kinds = ["step"] + (["jump"] if k and abs(frame - steps[k - 1][1]) > 1 else [])
        for kind in kinds if where is not None else []:
            c = out[kind]
            c[0] += 1
            if where != HELD:
                c[where] += 1
                c[3].append(wait)
    return out


def main(argv):
    lines = (line for path in argv for line in open(path, encoding="utf-8"))
    print("visit\tframes\tfill_frames\tsteps\tsteps_in_fill\tsteps_after\tjumps\tjumps_in_fill\tjumps_after\tunheld_waits_ms")
    total = {kind: [0, 0, 0, []] for kind in ("step", "jump")}
    seen = 0
    for visit, reports in sorted(visits(lines).items()):
        last = reports[-1]
        if last["schema"] < 7:
            continue
        seen += 1
        c = counts(last["steps"])
        for kind in total:
            total[kind] = [a + b for a, b in zip(total[kind], c[kind])]
        waits = ",".join("-" if w is None else str(w) for w in c["step"][3])
        print(f"{visit}\t{last['series']['frames']}\t{last['series']['fillFrames']}\t" + "\t".join(f"{n}" for kind in ("step", "jump") for n in c[kind][:3]) + f"\t{waits}")
    for kind, (told, fill, after, waits) in total.items():
        landed = [w for w in waits if w is not None]
        median = f"{statistics.median(landed):.0f} ms" if landed else "-"
        share = f"{(fill + after) / told:.1%}" if told else "-"
        print(f"# {kind}s told {told}: not held {share} ({fill} in the opening fill, {after} after); unheld wait median {median}"
              f" of {len(landed)} painted; {seen} visits", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
