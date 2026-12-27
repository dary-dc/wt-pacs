"""Each row of links.sh: what carried its frames, read from the wire and the app, against the arm it is written under.

    python3 lab/page-whole/android/carried.py OUT/rows.jsonl     a line a row, then `proved N of M`; exit 1 if a row is not
docs/app/evidence/app-links-in-the-whole-app.md §Protocol, the proofs.
"""

import json
import sys


def carried(row):
    """journal, port, ws or wt from what moved the bytes, or None when the evidence names none."""
    alpn = (row.get("wire") or {}).get("alpn") or {}
    app = (row.get("result") or {}).get("carried") or {}
    relayed = any(" session " in line and "opened" in line for line in row.get("relay_log") or [])
    ring = app.get("ringCounts") or {}
    if "h3" in alpn and "wt-pacs/1" not in alpn and not relayed and not app.get("postedArrays"):
        return "wt"
    if "wt-pacs/1" not in alpn:
        return None
    if relayed and not ring and not app.get("postedTexts"):
        return "ws"
    if ring.get("written", 0) > 0 and not app.get("postedArrays"):
        return "journal"
    if not ring and app.get("postedArrays", 0) > 0:
        return "port"
    return None


def exact(row):
    page = (row.get("result") or {}).get("page") or {}
    r = page.get("result") if isinstance(page, dict) else None
    if not isinstance(r, dict):
        return "no result"
    want = r.get("asked") if "asked" in r else r.get("n")
    return f"{r.get('exact')} of {want} exact, {r.get('inexact')} not" + (f", errors {r['errors'][:2]}" if r.get("errors") else "")


def port_notes(row):
    """The app's notes of what it dropped from the page's port, `port:` in its events."""
    result = row.get("result") or {}
    events = result.get("events") or result.get("timeout") or []
    return sum(1 for e in events if isinstance(e, str) and " port: " in e)


def main(path):
    rows = [json.loads(line) for line in open(path)]
    proved = 0
    for row in rows:
        got = carried(row)
        ok = got == row["label"]
        proved += ok
        app = (row.get("result") or {}).get("carried") or {}
        alive = row["pid_start"] and row["pid_start"] == row["pid_end"] and row["crash_lines"] == 0
        print(f"{row['webview'][:40]:40} {row['label']:8} {row['visit']:10} {row['drop'] or '-':10} carried {got or '?':8} "
              f"{'proved' if ok else 'NOT PROVED'} | {exact(row)} | link {app.get('link')} offered {app.get('offered')} "
              f"allowlisted {app.get('allowlisted')} isolated {app.get('isolated')} | ring {app.get('ringCounts')} "
              f"arrays {app.get('postedArrays')} | port notes {port_notes(row)} | alive {bool(alive)}")
    print(f"proved {proved} of {len(rows)}")
    return 0 if proved == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
