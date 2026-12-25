"""The keep-alive cells' table: one line per run from its rows (docs/native/evidence/client-keep-alive.md and
client-keep-alive-netem.md).
  keep_alive_rows.py OUT   prints runs.tsv: round, arm, end, pings, the route via b less the change in ms, resume ms
  from the change, resume ms from Wi-Fi lost (the client's netlink del_addr)
"""
import sys
from pathlib import Path


def read(rows):
    events = [line.split("\t") for line in rows.read_text().splitlines()[1:]]
    lost = next(int(e[0]) for e in events if e[1] == "netlink" and e[4] == "del_addr")
    change = next(int(e[0]) for e in events if e[1] == "change")
    route = next(int(e[0]) for e in events if e[1] == "netlink" and e[4] == "new_route")
    end = next(e[4] for e in events if e[1] == "end")
    pings = end.split("pings=")[1].split()[0] if "pings=" in end else "-"  # a client before its keep-alive
    after = [int(e[0]) for e in events if e[1] == "last_byte" and int(e[0]) > change]
    resume = f"{(after[0] - change) / 1000:.0f}" if after else "-"
    resume_from_lost = f"{(after[0] - lost) / 1000:.0f}" if after else "-"
    return end.split()[0], pings, f"{(route - change) / 1000:.1f}", resume, resume_from_lost


def runs(out):
    """(round, arm, run directory) in the order run, from either cell's order.tsv."""
    for line in (out / "order.tsv").read_text().splitlines():
        if line.startswith("#"):
            continue
        round_, *fields = line.split("\t")
        if fields[-1].lstrip("-").isdigit():  # emulated.py's: one run per line, its arm, settle_ms and exit code
            yield round_, fields[0], out / f"{int(round_):02d}-{fields[0]}"
        else:  # keep_alive_cell.sh's: a round's arms on one line
            yield from ((round_, arm, out / f"{round_}-{arm}") for arm in fields)


def main(out):
    print("round\tarm\tend\tpings\troute_ms\tresume_ms\tresume_from_lost_ms")
    for round_, arm, run in runs(out):
        print(round_, arm, *read(run / "rows.tsv"), sep="\t")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
