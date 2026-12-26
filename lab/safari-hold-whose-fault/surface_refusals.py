"""Per Safari round kept in <image dir>/stacks/<arm>-<order>-log.txt: the web content process's refused IOSurfaces and
the hold's two log names, beside summary.py's reading. Usage: surface_refusals.py <image dir>..."""
import re
import sys
from pathlib import Path

REFUSED = "IOSurface creation failed"
WEB_CONTENT = "WebContent["
KEPT_LINES = 400


def counts(text):
    """A kept log's counts; `cut` when it holds KEPT_LINES lines (counts then lower bounds); `webContent`, the web content
    process's lines, its own or forwarded by the browser's process: with none, a refusal of 0 is unread."""
    lines = text.splitlines()
    return {
        "refused": sum(REFUSED in x for x in lines),
        "flushFailed": sum("FlushContextSync" in x for x in lines),
        "unresponsive": sum("became unresponsive" in x for x in lines),
        "webContent": sum(WEB_CONTENT in x for x in lines),
        "cut": len(lines) >= KEPT_LINES,
    }


def rounds(image_dir):
    """[(arm, order, counts)] in the order of the rounds."""
    found = []
    for p in (image_dir / "stacks").glob("*-log.txt"):
        arm, order = re.fullmatch(r"(.+)-(\d+)-log\.txt", p.name).groups()
        found.append((arm, int(order), counts(p.read_text(errors="replace"))))
    return sorted(found, key=lambda r: r[1])


def main():
    for d in map(Path, sys.argv[1:]):
        for arm, order, c in rounds(d):
            mark = "≥" if c["cut"] else ""
            refused = f"{mark}{c['refused']}" if c["webContent"] else "unread (no line of the web content process)"
            print(f"{d.parent.name}/{d.name} {arm} order {order}: refused {refused}, flushFailed {mark}{c['flushFailed']}, unresponsive {mark}{c['unresponsive']}, web content lines {mark}{c['webContent']}")


if __name__ == "__main__":
    main()
