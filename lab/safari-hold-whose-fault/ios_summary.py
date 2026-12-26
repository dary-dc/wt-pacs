"""The iOS simulator rounds read from the simulator's own screen and WebKit log, and each page's verdict per runtime,
as pre-registered in docs/client/evidence/safari-hold-whose-fault.md §5. Usage: ios_summary.py <ios dir>"""
import json
import re
import sys
from pathlib import Path

import summary

NEAR = summary.NEAR_LEVELS
LIT_SHARE = 0.05


def shot_time(path):
    return float(re.match(r"shot-\w+-([\d.]+)\.png", path.name).group(1))


def colour_on_screen(png):
    """The step whose colour covers the most of the screen, if any covers LIT_SHARE of it; else None."""
    w, h, ch, rows = summary.draws.png_pixels(png)
    want = [[round(255 * c) for c in col] for col in summary.COLOURS]
    counts, points = [0] * len(want), 0
    for y in range(0, h, 8):
        for x in range(0, w * ch, 8 * ch):
            points += 1
            px = rows[y][x:x + 3]
            for i, col in enumerate(want):
                if all(abs(px[k] - col[k]) <= NEAR for k in range(3)):
                    counts[i] += 1
                    break
    best = max(range(len(want)), key=counts.__getitem__)
    return best if counts[best] >= LIT_SHARE * points else None


def right_half_moved(a, b):
    (w, h, ch, ra), (_, _, _, rb) = summary.draws.png_pixels(a), summary.draws.png_pixels(b)
    points = [(y, x) for y in range(h // 5, 4 * h // 5, 4) for x in range((w // 2 + 8) * ch, w * ch, 4 * ch)]
    return sum(1 for y, x in points if max(abs(ra[y][x + k] - rb[y][x + k]) for k in range(3)) > 16) / len(points)


def reading(arm, shots, log_text, page=None):
    """One round. shots: [(seconds from the URL's opening, png bytes)] in order; page: the smallest page's own log."""
    r = {"logged": "FlushContextSync" in log_text or "became unresponsive" in log_text}
    if arm == "smallest":
        r["colours"] = [colour_on_screen(p) for _, p in shots]
        r["shown"] = r["colours"][-1] == 7
        if page:
            got = {e["step"]: e["at"] - page["startedAt"] for e in page["events"] if e.get("kind") == "cleared"}
            r["delays"] = [got[i] - summary.sent_at(i) if i in got else None for i in range(8)]
        delays = r.get("delays") or [None]
        late = page is not None and any(d is None or d > summary.LATE_MS for d in delays)
        r["prompt"] = page is not None and not late and all(d <= summary.PROMPT_MS for d in delays) and r["shown"]
        r["held"] = r["logged"] or late
    else:
        early, late = shots[:2], shots[-2:]
        r["moved"] = [round(right_half_moved(early[0][1], early[1][1]), 4), round(right_half_moved(late[0][1], late[1][1]), 4)]
        r["prompt"] = all(m > summary.MOVED_SHARE for m in r["moved"])
        r["held"] = r["logged"]
    return r


def main():
    out = Path(sys.argv[1])
    for runtime in sorted(out.glob("ios-*")):
        by_arm = {}
        for d in sorted(runtime.iterdir(), key=lambda p: int(p.name.rsplit("-", 1)[1])):
            arm = d.name.rsplit("-", 1)[0]
            shots = [(shot_time(p), p.read_bytes()) for p in sorted(d.glob("shot-*.png"))]
            try:
                page_file = d / "page.json"
                page = json.loads(page_file.read_text()) if page_file.exists() and page_file.read_text().strip() else None
                r = reading(arm, shots, (d / "log.txt").read_text(errors="replace"), page)
            except Exception as e:  # a round that cannot be read is void, named
                r = {"void": str(e)[:200]}
            by_arm.setdefault(arm, []).append(r)
            print(f"{runtime.name} {d.name}: {json.dumps(r)}")
        for arm, readings in sorted(by_arm.items()):
            print(f"{runtime.name} {arm}: {summary.verdict(readings, None)}")


if __name__ == "__main__":
    main()
