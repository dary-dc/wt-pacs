"""One line per round from drive.py's rows: what the monitor said after the cut, what the arm did, what arrived.
docs/transport/evidence/native-change-on-apple.md §What is read"""
import json
import sys
from pathlib import Path

COLUMNS = ("order arm cut monitor trigger end monitor_ms change_ms acted_ms resume_ms whole sent_per_needed conns "
           "send_errors first_monitor_after_cut deladdr_ms why send_error_from_deladdr_ms change_from_deladdr_ms "
           "acted_from_deladdr_ms next_whole_from_deladdr_ms").split()


def read(path):
    rows = []
    for line in path.read_text().splitlines()[1:]:
        t, event, frame, size, note = line.split("\t", 4)
        rows.append((int(t), event, None if frame == "-" else int(frame), None if size == "-" else int(size), note))
    return sorted(rows, key=lambda r: r[0])


def ms(t, since):
    return "-" if t is None or since is None else f"{(t - since) / 1000:.1f}"


def first(rows, event, after):
    return next((r for r in rows if r[1] == event and (after is None or r[0] >= after)), None)


def summary(round_, rows):
    cut = first(rows, "switch", None)
    at = cut[0] if cut else None
    monitor = first(rows, "monitor", at) if at is not None else None
    change = first(rows, "change", None)
    acted = next((r for r in rows if r[1] in ("move", "dial") and r[0] > (at or 0) and "conn=0 " not in r[4]), None)
    resume = first(rows, "last_byte", at) if at is not None else None
    whole = {r[2]: r[3] for r in rows if r[1] == "last_byte"}
    deladdr = next((r for r in rows if r[1] == "watch" and r[4].startswith("RTM_DELADDR") and r[0] >= (at or 0)), None)
    zero = deladdr and deladdr[0]
    send_error = first(rows, "send_error", at) if at is not None else None
    next_whole = first(rows, "last_byte", change[0]) if change else None
    end = next((r[4] for r in rows if r[1] == "end"), "none")
    fields = dict(f.split("=", 1) for f in end.split()[1:] if "=" in f)
    needed = sum(whole.values())
    sent = int(fields.get("udp_rx", 0))
    return {
        "order": round_["order"], "arm": round_["arm"], "cut": round_["cut"],
        "monitor": "heard" if round_["monitor"] else "dropped", "end": end.split()[0],
        "monitor_ms": ms(monitor and monitor[0], at), "change_ms": ms(change and change[0], at),
        "acted_ms": ms(acted and acted[0], at), "resume_ms": ms(resume and resume[0], at),
        "whole": f"{len(whole)}/64", "sent_per_needed": f"{sent / needed:.3f}" if needed and sent else "-",
        "conns": fields.get("conns", "-"), "send_errors": sum(1 for r in rows if r[1] == "send_error"),
        "first_monitor_after_cut": monitor[4].replace("\t", " ") if monitor else "-",
        "trigger": round_.get("trigger", "os"), "deladdr_ms": ms(zero, at),
        "why": change[4].split()[0] if change else "-",
        "send_error_from_deladdr_ms": ms(send_error and send_error[0], zero),
        "change_from_deladdr_ms": ms(change and change[0], zero),
        "acted_from_deladdr_ms": ms(acted and acted[0], zero),
        "next_whole_from_deladdr_ms": ms(next_whole and next_whole[0], zero),
    }


def main(run):
    print("\t".join(COLUMNS))
    for line in (run / "rounds.jsonl").read_text().splitlines():
        round_ = json.loads(line)
        path = run / round_["rows"]
        s = summary(round_, read(path)) if path.exists() else {**round_, "end": "no-rows"}
        print("\t".join(str(s.get(c, "-")) for c in COLUMNS))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
