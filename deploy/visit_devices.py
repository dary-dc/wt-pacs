#!/usr/bin/env python3
"""The kept visit reports on stdin, counted by the reader's system and browser engine: one visit once, team and lines
that do not parse left out. docs/app/evidence/readers-devices.md §Our own readers

  docker compose exec server sh -c 'cat /reports/visits*.log' | python3 -I deploy/visit_devices.py
"""
import json
import sys
from collections import Counter


def last_of_each_visit(lines):
    visits, unread = {}, 0
    for line in lines:
        try:
            report = json.loads(json.loads(line)["report"])
            key, sent, device = report["visit"], report.get("sent", 0), report.get("device") or {}
            if not (isinstance(key, str) and isinstance(sent, (int, float)) and isinstance(device, dict)
                    and isinstance(device.get("system", ""), str)):
                raise TypeError("a field of another type than the viewer writes")
        except (ValueError, KeyError, TypeError):
            unread += line.strip() != ""
            continue
        if key not in visits or sent >= visits[key].get("sent", 0):
            visits[key] = report
    return visits.values(), unread


def counts(lines):
    reports, unread = last_of_each_visit(lines)
    readers = [r for r in reports if r.get("from", "user") == "user"]
    devices = [r.get("device") or {} for r in readers]
    by_system = Counter((d.get("system", "unknown"), "phone or tablet" if d.get("mobile") else "computer") for d in devices)
    by_engine = Counter(f'{d.get("engine", "unknown")} {d.get("major") or "?"}' for d in devices)
    return len(readers), len(reports) - len(readers), unread, by_system, by_engine


def table(title, counter, total):
    rows = [f"{title}"] + [f"  {' / '.join(k) if isinstance(k, tuple) else k:<32} {n:>6}  {100 * n / total:5.1f} %" for k, n in counter.most_common()]
    return "\n".join(rows)


def main():
    readers, team, unread, by_system, by_engine = counts(sys.stdin)
    print(f"visits {readers} (team {team} and unreadable lines {unread} left out)")
    if readers:
        print(table("system / kind", by_system, readers))
        print(table("engine major", by_engine, readers))


if __name__ == "__main__":
    main()
