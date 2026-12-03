# SCROLL-UX's feel.py with one change: INIT, the slices decoded when the hand starts, apart from AHEAD. Run: python3 warm.py
"""SCROLL-UX: what each scroll mode paints when the hand outruns the decoders (derived, a model, nothing run).

Inputs, measured on one phone (docs/design/window.md on claude/window-v1): three decoders, 134 ms a view slice
alone, ~22 slices a second together. Assumed: a 60 Hz display; the 7 slices ahead of the reader already decoded
(read from the device's cache) when the hand starts; the stack long enough never to end; slices passed leave the
decode queue (PR 478). Run: python3 feel.py
"""
import math

TICK = 1 / 60          # assumed: 60 Hz display
DECODE = 0.134         # measured: one view slice on the phone's decoder
DECODERS = 3           # measured: three decoders
AHEAD = 7
INIT = 7
LAG = 0.150            # SCROLL-FEEL's default lag for `close`


def run(mode, rate, steps, pause_after=None):
    """The hand makes `steps` single steps at `rate` a second from slice 0; returns what the reader sees."""
    hand_at = [k / rate for k in range(steps + 1)]          # when the hand reached slice k
    decoded = {s: 0.0 for s in range(INIT + 1)}             # slice -> time it was ready
    busy = []                                               # (done_time, slice)
    shown, r, t = [(0.0, 0)], 0, 0.0                        # painted (time, slice); reader's slice
    hand = 0
    dropped = 0
    stop = hand_at[-1]
    hand_time = list(hand_at)
    while True:
        t += TICK
        # the hand's steps up to t
        while hand < steps and hand_at[hand + 1] <= t:
            if mode == "every-held" and hand > r:           # the next slice not yet painted: the step is not taken
                dropped += 1
                hand_at.pop(hand + 1)
                steps -= 1
                hand_at[hand + 1:] = hand_at[hand + 1:]
                continue
            hand += 1
        for d in [b for b in busy if b[0] <= t]:
            decoded.setdefault(d[1], d[0])
            busy.remove(d)
        # what to paint
        if mode in ("newest", "every-held") and hand in decoded and hand != shown[-1][1]:
            if mode == "newest" or hand == r + 1 or hand == r:
                r = hand
                shown.append((t, r))
        elif mode == "every-trail" and r < hand and (r + 1) in decoded:
            r += 1
            shown.append((t, r))
        elif mode == "close" and r < hand:
            limit = t - LAG                                  # the oldest step still within the lag
            ready = [s for s in range(r + 1, hand + 1) if s in decoded and (hand_at[s] >= limit or s == hand)]
            if (r + 1) in decoded and hand_at[r + 1] >= limit:
                ready = [r + 1]
            if ready:
                r = ready[0]
                shown.append((t, r))
        elif mode == "nearest":
            best = min(decoded, key=lambda s: (abs(s - hand), -s))
            if best != shown[-1][1]:
                r = best
                shown.append((t, r))
        # decoders: the nearest slices not held, from what the mode will paint next
        base = {"newest": hand, "nearest": hand, "every-held": r + 1}.get(mode, r + 1)
        if mode == "close":
            limit = t - LAG
            base = r + 1
            while base < hand and hand_at[base] < limit:
                base += 1
        span = range(base, max(base, hand) + AHEAD + 1)
        if mode == "close" and base < hand:                 # behind: the hand's slice first, so it lands within the lag
            span = [hand, *range(hand + 1, hand + AHEAD + 1), *range(base, hand)]
        want = [s for s in span if s not in decoded and all(b[1] != s for b in busy)]
        while len(busy) < DECODERS and want:
            s = want.pop(0)
            busy.append((t + DECODE, s))
        if hand == steps and shown[-1][1] == hand:
            break
        if t > 30:
            break
    passed = set(range(1, hand + 1))
    painted = {s for _, s in shown} & passed
    gaps = [b[0] - a[0] for a, b in zip(shown, shown[1:])]
    run.shown = shown
    return {
        "painted share": len(painted) / max(1, len(passed)),
        "hand's slices kept": hand / (hand + dropped) if hand + dropped else 1,
        "at the stop, the hand's slice after (s)": shown[-1][0] - stop,
        "longest still picture while moving (s)": max(gaps) if gaps else 0,
        "backwards paints": sum(1 for a, b in zip(shown, shown[1:]) if b[1] < a[1]),
    }


CASES = [
    ("reading pace, 30 slices at 9.4 a second (S-A's click and drag)", 9.4, 30),
    ("a burst, 8 slices at 25 a second (S4's detection pace)", 25, 8),
    ("held at 25 a second for 40 slices", 25, 40),
    ("far past it, a flick of 40 slices at 60 a second", 60, 40),
]
MODES = ["newest", "every-held", "every-trail", "close", "nearest"]

if __name__ == "__main__":
    for name, rate, steps in CASES:
        print(f"\n{name}")
        print("| mode | painted share | hand's slices kept | stop -> hand's slice (s) | longest still (s) | backwards |")
        print("| --- | --- | --- | --- | --- | --- |")
        for m in MODES:
            o = run(m, rate, steps)
            print(f"| {m} | {o['painted share']:.2f} | {o[chr(104)+'and'+chr(39)+'s slices kept']:.2f} | "
                  f"{o['at the stop, the hand' + chr(39) + 's slice after (s)']:.2f} | "
                  f"{o['longest still picture while moving (s)']:.2f} | {o['backwards paints']} |")


def timeline(rate=60, steps=40, every=0.1, until=1.2):
    """The slice on screen every `every` seconds of a flick, per mode, beside the hand's slice."""
    times = [round(k * every, 2) for k in range(int(until / every) + 1)]
    print("\nThe slice on screen, a flick of %d slices at %d a second (derived)\n" % (steps, rate))
    print("time (s)     " + " ".join(f"{x:>4.1f}" for x in times))
    print("hand         " + " ".join(f"{min(steps, math.floor(x * rate)):>4}" for x in times))
    for m in MODES:
        run(m, rate, steps)
        row = []
        for x in times:
            row.append(max([s for t, s in run.shown if t <= x] or [0]) if m != "nearest" else [s for t, s in run.shown if t <= x][-1])
        print(f"{m:<12} " + " ".join(f"{v:>4}" for v in row))


if __name__ == "__main__":
    timeline()
