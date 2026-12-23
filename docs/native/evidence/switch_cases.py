"""The reader's expected wait per reading hour for three first versions; switch-cases.md §4.

Change a weight with name=value, e.g. `python3 switch_cases.py owed=0.3 rate_mbps=8`. Times in seconds.
"""

import sys

WEIGHTS = {
    "switches_per_hour": 2.53,
    "reading_share": 1.0,
    "owed": 0.1,
    "half_received": 0.5,
    "ack_late": 0.5,
    "family_unreachable": 0.0,
    "family_noticed": 1.0,
    "move_fails": 0.0,
    "frame_kb": 607.0,
    "rate_mbps": 30.0,
    "r_mobile": 0.080,
    "r_wifi": 0.040,
    "s_bound": 0.15,
    "d_os": 0.10,
    "d_silence": 3.0,
    "window_bytes": 240_000.0,
}

INSTANT = 0.1  # one wait; the client's "instant" line, docs/client/design.md

SHARED = ["signal", "bound socket", "dial off the event loop, with retries", "asks re-asked", "silence: dial, old dropped",
          "return check", "old closed from the new socket"]
PARTS = {
    "plain reconnect": SHARED,
    "make-before-break": SHARED + ["two connections, take back, abandon", "a callback on mobile for maxMsToLive",
                                   "ask ownership, re-ask at the deadline", "first copy wins"],
    "move": SHARED + ["rebind on the signal", "reachability check"],
}


def transfer(size_bytes, w):
    """X(B): from a fresh window that doubles each round trip, the sender stalling when a window ends early."""
    rate, rtt, window = w["rate_mbps"] * 1e6 / 8, w["r_mobile"], w["window_bytes"]
    t, left = 0.0, size_bytes
    while left > 0:
        chunk = min(window, left)
        t += chunk / rate
        left -= chunk
        if left > 0:
            t += max(0.0, rtt - window / rate)
            window *= 2
    return t


def waits(w):
    frame = w["frame_kb"] * 1000
    whole, rest = transfer(frame, w), transfer(frame / 2, w)
    dial = w["s_bound"] + w["d_os"] + 2 * w["r_mobile"] + whole
    late = w["ack_late"] * w["r_mobile"]
    moved = w["half_received"] * (dial - whole + rest) + (1 - w["half_received"]) * dial + late
    unreachable = dial + (1 - w["family_noticed"]) * w["d_silence"]
    fu, mf = w["family_unreachable"], w["move_fails"]
    lost = {
        "plain reconnect": dial,
        "make-before-break": dial,
        "move": fu * unreachable + (1 - fu) * ((1 - mf) * moved + mf * (w["d_silence"] + dial)),
    }
    back_dial = w["d_os"] + 2 * w["r_wifi"] + whole
    back = {
        "plain reconnect": back_dial,
        "make-before-break": 0.0,
        "move": fu * (1 - w["family_noticed"]) * w["d_silence"] + (1 - fu) * mf * (w["d_silence"] + back_dial),
    }
    exposed = w["switches_per_hour"] * w["reading_share"] * w["owed"] / 2
    per_hour = {shape: exposed * (lost[shape] + back[shape]) for shape in PARTS}
    return per_hour, lost, back, whole - rest


def main(argv):
    w = dict(WEIGHTS)
    for arg in argv:
        name, value = arg.split("=")
        if name not in w:
            sys.exit(f"unknown weight {name}; one of {', '.join(w)}")
        w[name] = float(value)
    per_hour, lost, back, saved = waits(w)
    print("weights: " + ", ".join(f"{k}={v:g}" for k, v in w.items()))
    print(f"half a frame kept by a move (delta X): {saved:.3f} s")
    for shape, total in per_hour.items():
        print(f"{shape:18} parts {len(PARTS[shape]):2}  Wi-Fi lost {lost[shape]:.3f} s  "
              f"Wi-Fi back {back[shape]:.3f} s  per reading hour {total:.3f} s")
    print("the move also pins the server to one address and a balancer that routes by connection ID, if any")
    gaps = [lost["make-before-break"] - lost["move"], back["make-before-break"] - back["move"]]
    largest = max(gaps, key=abs)
    if abs(largest) < INSTANT:
        verdict = "a tie: neither order changes a wait the reader can tell"
    else:
        verdict = "the move" if largest > 0 else "make-before-break"
        verdict = f"{verdict} is quicker by more than the instant line on one wait"
    print(f"move saves {lost['make-before-break'] - lost['move']:+.3f} s a Wi-Fi-lost wait, "
          f"{back['make-before-break'] - back['move']:+.3f} s a Wi-Fi-back wait, "
          f"{per_hour['make-before-break'] - per_hour['move']:+.3f} s per reading hour: {verdict}")


if __name__ == "__main__":
    main(sys.argv[1:])
