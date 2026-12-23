"""The reader's expected wait per reading hour for three first versions; switch-cases.md §4.

Change a weight with name=value, e.g. `python3 switch_cases.py owed=0.3 rate_mbps=8`. Times in seconds.
"""

import sys

WEIGHTS = {
    "switches_per_hour": 2.53,
    "reading_share": 1.0,
    "owed": 0.1,
    "half_received": 0.5,
    "family_unreachable": 0.0,
    "family_checked": 1.0,
    "frame_kb": 607.0,
    "rate_mbps": 30.0,
    "r_mobile": 0.080,
    "r_wifi": 0.040,
    "s_bound": 0.15,
    "d_os": 0.10,
    "d_silence": 3.0,
    "window_bytes": 240_000.0,
}

INSTANT = 0.1  # the client's "instant" line, docs/client/design.md

PARTS = {
    "plain reconnect": ["signal", "bound socket", "dial and retries", "asks re-asked", "silence", "return check"],
    "make-before-break": ["signal", "bound socket", "dial and retries", "asks re-asked", "silence", "return check",
                          "two connections", "ask ownership and deadline", "first copy wins", "close from new socket"],
    "move": ["signal", "bound socket", "dial and retries", "asks re-asked", "silence", "return check",
             "rebind on signal", "reachability check", "failed move to dial"],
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
    dial = w["s_bound"] + w["d_os"] + 2 * w["r_mobile"]
    lost = {
        "plain reconnect": dial + whole,
        "make-before-break": dial + whole,
        "move": w["half_received"] * (dial + rest)
        + (1 - w["half_received"]) * (dial + 0.5 * w["r_mobile"] + whole),
    }
    back_dial = w["d_os"] + 2 * w["r_wifi"] + whole
    back = {"plain reconnect": back_dial, "make-before-break": 0.0, "move": 0.0}
    family_extra = {"plain reconnect": 0.0, "make-before-break": 0.0,
                    "move": (1 - w["family_checked"]) * w["d_silence"]}
    exposed = w["switches_per_hour"] * w["reading_share"] * w["owed"] / 2
    per_hour = {
        shape: exposed * (lost[shape] + back[shape]) + 2 * exposed * w["family_unreachable"] * family_extra[shape]
        for shape in PARTS
    }
    return per_hour, lost, back, whole - rest, 2 * exposed


def main(argv):
    w = dict(WEIGHTS)
    for arg in argv:
        name, value = arg.split("=")
        if name not in w:
            sys.exit(f"unknown weight {name}; one of {', '.join(w)}")
        w[name] = float(value)
    per_hour, lost, back, saved, exposures = waits(w)
    print("weights: " + ", ".join(f"{k}={v:g}" for k, v in w.items()))
    print(f"half a frame kept by a move (delta X): {saved:.3f} s")
    for shape, total in per_hour.items():
        print(f"{shape:18} parts {len(PARTS[shape]):2}  Wi-Fi lost {lost[shape]:.3f} s  "
              f"Wi-Fi back {back[shape]:.3f} s  per reading hour {total:.3f} s")
    print("the move also pins the server to one address, or to a balancer that routes by connection ID")
    gap = per_hour["make-before-break"] - per_hour["move"]
    per_wait = gap / exposures if exposures else 0.0
    if abs(per_wait) < INSTANT:
        verdict = "a tie: neither order changes a wait the reader can tell"
    else:
        verdict = "move first" if per_wait > 0 else "reconnect first"
    print(f"move saves {gap:+.3f} s per reading hour, {per_wait:+.3f} s per wait, against make-before-break: {verdict}")


if __name__ == "__main__":
    main(sys.argv[1:])
