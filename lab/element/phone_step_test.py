#!/usr/bin/env python3
"""phone_step.py's reading of cell S (docs/design/us-element.md §6) on made-up opens and log lines."""
import copy
import sys

import phone_step

failures = []


def check(ok, claim):
    print(f"{'PASS' if ok else 'FAIL'} {claim}")
    if not ok:
        failures.append(claim)


def open_(seq, g, start, plant=None, unread=0, shown=None):
    moves = []
    for rule in ("T0", "TM"):
        for i, (kind, k) in enumerate([("forward", k) for k in range(1, 64)] + [("back", k) for k in range(62, -1, -1)]):
            read = None if i < unread else (shown or k + 1) if k == plant else k
            moves.append(dict(kind=kind, rule=rule, asked=k, read=read, seekedMs=5.0, callbackMs=15.0 + g / 4, presentedFrames=i))
    return dict(seq=seq, g=g, round=0, start=start, end=start + 900, periodMs=16.7, moves=moves,
                loop=dict(frames=[], dropped=0, total=192), device={}, temperature=30.0)


def opens(**kw):
    return [open_(i, g, 10_000 * i, **kw) for i, g in enumerate((1, 8, 16))]


def log(names_at):
    return [f"  {ms / 1000:.3f}  123  456 I CCodec  : setting up '{name}'" for ms, name in names_at]


def main():
    """Claims, each a reading the protocol fixes."""
    s = phone_step.verdict(opens(plant=37), [])
    c = phone_step.claims(s, 37, True)
    check(c["every wrong move was asked 37 and read 38"] and c["the plant read wrong at every G and rule"],
          "a planted frame 37 read as 38 passes the plant's claims at every G and rule")
    check(not c["every move read the frame asked"], "the planted frame fails the exactness claim")
    check(not phone_step.claims(phone_step.verdict(opens(), []), 37, False)["the plant read wrong at every G and rule"],
          "a clip with no plant fails the plant's claims")
    shifted = opens(plant=36)
    check(not phone_step.claims(phone_step.verdict(shifted, []), 37, False)["every wrong move was asked 37 and read 38"],
          "a wrong frame other than the plant fails the plant's claims")
    check(not phone_step.claims(phone_step.verdict(opens(plant=37, shown=39), []), 37, False)["every wrong move was asked 37 and read 38"],
          "the plant read as a number other than 38 fails the plant's claims")
    one = opens()
    one[1] = open_(1, 8, 10_000, plant=37)
    check(not phone_step.claims(phone_step.verdict(one, []), 37, False)["the plant read wrong at every G and rule"],
          "the plant read wrong at G 8 alone fails the plant's claims")

    hw = log([(100, "c2.qti.av1.decoder"), (10_100, "c2.android.av1.decoder")])
    s = phone_step.verdict(opens(), hw)
    check(s["paths"] == {"hardware": 1, "software": 1, "none named": 1}, "each open's path is read from its own span of the log")
    check(s["counted"] == "hardware" and s["moves"] == 252, "with a hardware open, only hardware opens are counted")
    s = phone_step.verdict(opens(), [])
    check(s["counted"].startswith("every open") and s["moves"] == 756,
          "with none hardware, every open is counted and the summary says so")

    check(not phone_step.verdict(opens(unread=1), [])["void"], "2 failed reads in 252 an open (0.8 %) do not void the cell")
    check(phone_step.verdict(opens(unread=2), [])["void"], "4 in 252 an open (1.6 %) void it")

    slow = copy.deepcopy(opens())
    slow[2]["moves"][0]["callbackMs"] = 22.0
    slow[2]["moves"][1]["callbackMs"] = None
    s = phone_step.verdict(slow, [])
    check(s["callback_ms"]["G16 forward"]["slow"] == 2 and s["callback_ms"]["G16 forward"]["no_callback"] == 1,
          "a callback over 1.3 display periods, or none, counts slow; none is also counted apart")
    check(s["differs_from_g1"]["G16 forward"]["differs"], "G 16's median 3.75 ms over G 1's, with no spread between opens, differs")

    print(f"{len(failures)} failed" if failures else "all claims hold")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
