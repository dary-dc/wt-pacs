"""The keep-alive cell's table: one line per run from its rows (docs/native/evidence/client-keep-alive.md).
  keep_alive_rows.py OUT   prints runs.tsv: round, arm, end, pings, the last packet sent before the route via b, resume ms
"""
import sys
from pathlib import Path


def read(rows):
    events = [line.split("\t") for line in rows.read_text().splitlines()[1:]]
    change = next(int(e[0]) for e in events if e[1] == "change")
    route = next(int(e[0]) for e in events if e[1] == "netlink" and e[4] == "new_route")
    end = next(e[4] for e in events if e[1] == "end")
    pings = end.split("pings=")[1].split()[0]
    after = [int(e[0]) for e in events if e[1] == "last_byte" and int(e[0]) > change]
    resume = f"{(after[0] - change) / 1000:.0f}" if after else "-"
    return end.split()[0], pings, f"{(route - change) / 1000:.1f}", resume


def main(out):
    print("round\tarm\tend\tpings\troute_ms\tresume_ms")
    for line in (out / "order.tsv").read_text().splitlines():
        if line.startswith("#"):
            continue
        round_, *arms = line.split("\t")
        for arm in arms:
            print(round_, arm, *read(out / f"{round_}-{arm}" / "rows.tsv"), sep="\t")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
