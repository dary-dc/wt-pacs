#!/usr/bin/env python3
"""LINK-CEILING-REVIEW's own floors, written without floor.py: each relay form's parameters parsed from run.mjs's FORMS,
an ACK-clocked slow start simulated round by round, the initial window per controller (cubic 12 000 B, quinn's BBR 240 000 B).

usage: refloor.py <run.mjs> <cells-1211.tsv>
"""
import math
import re
import sys

PAYLOAD = 1200
IW = {"cubic": 12_000, "bbr": 240_000}


def relay_forms(run_mjs):
    """{form: (bit/s, rtt s, mean loss)} from run.mjs's FORMS table; delay is one way on each direction."""
    text = open(run_mjs).read()
    forms = {}
    for name, args in re.findall(r'^\s*([A-Z0-9]+): \[(.*?)\],?\s*$', text, re.M):
        a = re.findall(r'"([^"]+)"', args)
        kv = {a[i]: a[i + 1] for i in range(0, len(a) - 1) if a[i].startswith("--")}
        rate = float(kv["--rate-kbit"]) * 1e3
        rtt = 2 * float(kv["--delay-ms"]) / 1e3
        loss = float(kv.get("--loss", 0)) / 100
        if "...ge(1)" in args:
            r = 100 / 3.5 / 100
            p = 0.01 * (100 / 3.5) / 0.99 / 100
            loss = p / (p + r)
        forms[name] = (rate, rtt, loss)
    return forms


def link(size, bps, rtt, loss):
    return rtt + size * 8 / (bps * (1 - loss))


def new_window(size, bps, rtt, loss, iw):
    """Ask at 0, arrives rtt/2; the server sends min(cwnd, left) a round, cwnd doubling, never faster than the link."""
    size = size / (1 - loss)
    t, left, cwnd = rtt / 2, size, iw
    while True:
        flight = min(cwnd, left)
        serial = flight * 8 / bps
        left -= flight
        if left <= 0:
            return t + serial + rtt / 2
        t += max(rtt, serial)
        cwnd *= 2


def main(run_mjs, cells):
    forms = relay_forms(run_mjs)
    for name, (bps, rtt, loss) in forms.items():
        print(f"# {name}: {bps / 1e6:g} Mbit/s, rtt {rtt * 1e3:g} ms, loss {loss:.4f}, bdp {bps * rtt / 8:,.0f} B")
    print("cell\tform\tstart\tpage_link\tmy_link\tpage_sender\tmy_new_cubic\tmy_new_bbr\tafter_ms\tafter/my_floor_for_after")
    for line in open(cells):
        f = line.rstrip("\n").split("\t")
        if f[0] == "row":
            continue
        row, cell, form, start, plink, psender, _, before, after = f[:9]
        if "@" in form:
            bps, rtt, loss = 53e6, int(form.split("@")[1]) / 1e3, 0.0
        else:
            bps, rtt, loss = forms[form]
        size = SIZES[(row, cell.split(",")[0].split(" (")[0])] if (row, cell.split(",")[0].split(" (")[0]) in SIZES else None
        if size is None:
            continue
        l = link(size, bps, rtt, loss) * 1e3
        nc = new_window(size, bps, rtt, loss, IW["cubic"]) * 1e3
        nb = new_window(size, bps, rtt, loss, IW["bbr"]) * 1e3
        floor_after = nb if start == "new" else l
        ratio = "-" if after == "-" else f"{float(after) / floor_after:.2f}"
        print(f"{cell}\t{form}\t{start}\t{plink}\t{l:.0f}\t{psender}\t{nc:.0f}\t{nb:.0f}\t{after}\t{ratio}")


SIZES = {}
for r, c, s in [("RANKED-ADOPT", "J1 jump", 928_332), ("RANKED-ADOPT", "J3 jump", 2_320_830), ("RANKED-ADOPT", "X exact", 2_148_203),
                ("READ-AHEAD-O1", "J1 jump", 928_332), ("READ-AHEAD-O1", "X exact", 2_148_203),
                ("H3-HOST-RUN", "C1x exact frame after 1 s", 77_593), ("H3-HOST-RUN", "C0 cold first frame", 2_100_000),
                ("H3-HOST-RUN", "C2r DBT fill 0-15", 34_277_351), ("H3-HOST-RUN", "C2a frame 40 after 1 s", 2_123_432),
                ("H3-HOST-RUN", "C1f ultrasound fill", 466_786)]:
    SIZES[(r, c)] = s

if __name__ == "__main__":
    main(*sys.argv[1:3])
