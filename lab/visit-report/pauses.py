#!/usr/bin/env python3
"""lab/visit-report/pauses.py [--over S] visits-*.log ...: each visit's pauses between the reader's steps longer than S
seconds (default 30, QUIC's idle timeout here), split by whether the page was hidden inside them, one TSV row a visit and
a summary. docs/native/evidence/reconnect-only-cases.md §5"""
import json
import sys


def visits(lines):
    """The kept reports of each visit, ordered as the page sent them."""
    by_visit = {}
    for line in lines:
        if not line.strip():
            continue
        try:
            report = json.loads(json.loads(line)["report"])
        except (ValueError, KeyError, TypeError):
            continue
        if report.get("schema", 0) >= 4 and isinstance(report.get("steps"), list):
            by_visit.setdefault(report["visit"], []).append(report)
    for reports in by_visit.values():
        reports.sort(key=lambda r: r["sent"])
    return by_visit


def hides(reports):
    """The page's times (ms from opening) at each hide: every report but the one sent at the fill's end."""
    fill = next((r for r in reports if r.get("fillMs") is not None), None)
    return [r["openMs"] for r in reports if r is not fill]


def pauses(reports, over_ms):
    """`(start, length, hidden, next wait)` of each gap between steps over `over_ms`, from the visit's last report."""
    last = reports[-1]
    hidden_at = hides(reports)
    steps = last["steps"]
    found = []
    for (at, *_), (next_at, _, wait, *_) in zip(steps, steps[1:]):
        if next_at - at > over_ms:
            hidden = any(at <= h < next_at for h in hidden_at)
            found.append((at, next_at - at, hidden, wait))
    return found


def main(argv):
    over_s = 30.0
    if argv[:1] == ["--over"]:
        over_s, argv = float(argv[1]), argv[2:]
    lines = (line for path in argv for line in open(path, encoding="utf-8"))
    print("visit\topen_s\tsteps\tleft_out\tin_front\tin_front_s\thidden\tnext_waits_ms")
    open_ms = front = hidden = 0
    for visit, reports in sorted(visits(lines).items()):
        last = reports[-1]
        found = pauses(reports, over_s * 1000)
        shown = [p for p in found if not p[2]]
        open_ms += last["openMs"]
        front += len(shown)
        hidden += len(found) - len(shown)
        waits = ",".join("-" if p[3] is None else str(p[3]) for p in shown)
        print(f"{visit}\t{last['openMs'] / 1000:.0f}\t{len(last['steps'])}\t{last.get('stepsLeftOut', 0)}\t{len(shown)}\t"
              f"{','.join(f'{p[1] / 1000:.0f}' for p in shown)}\t{len(found) - len(shown)}\t{waits}")
    hours = open_ms / 3.6e6
    rate = f"{front / hours:.1f}" if hours else "-"
    print(f"# pauses over {over_s:g} s: {front} in front, {hidden} with a hide inside; {hours:.2f} h open, "
          f"{rate} in front per open hour", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
