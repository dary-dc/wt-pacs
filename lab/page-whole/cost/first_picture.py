"""The first picture's steps per traced visit, ms from the page's connect, and (a) less (b) per round:
first_picture.py OUT. Page and relay stamps share the device's clock: docs/app/evidence/relay-first-picture.md §The trace."""
import json
import re
import sys
from pathlib import Path

PAGE = [("dial", "boot", "dial"), ("session open", "boot", "sessionOpen"), ("decoders ready", "boot", "decodersReady"),
        ("last byte", "first", "lastByte"), ("decoded", "first", "decoded"), ("at the view", "first", "page"),
        ("painted", "first", "painted")]
RELAY = [("relay: page's socket", r"opened, opening ask"), ("relay: QUIC connected", r"QUIC connected"),
         ("relay: first stream", r"from the server: a stream"), ("relay: frame read", r"from the server: frame {i}$"),
         ("relay: frame to the page", r"to the page: frame {i}$")]


def steps(visit: dict, relay_log: str) -> dict:
    """Each step's ms from `issuedAt`; a step the visit did not stamp is absent."""
    t = visit["result"]["page"]["timing"]
    at = t["issuedAt"]
    out = {name: round(t[part][key] - at) for name, part, key in PAGE if t[part].get(key) is not None}
    first = t["first"]["i"]
    for name, pattern in RELAY:
        rx = re.compile(r"^(\d+\.\d+) session 1 " + pattern.format(i=first), re.M)
        if m := rx.search(relay_log):
            out[name] = round(float(m[1]) * 1000 - at)
    out["first picture"] = round(visit["result"]["page"]["firstShownMs"])
    return out


CHAIN = ["dial", "session open", "last byte", "decoded", "at the view", "painted"]


def segments(s: dict) -> dict:
    """The page's chain from the connect cut at each stamp: `to <step>`, ms; they sum to `painted`."""
    out, last = {}, 0
    for k in CHAIN:
        if k in s:
            out[f"to {k}"], last = s[k] - last, s[k]
    return out


def differences(a: dict, b: dict) -> dict:
    """(a) less (b) for each step both stamped."""
    return {k: a[k] - b[k] for k in a if k in b}


def main(out: Path):
    visits = {}
    for d in sorted(out.glob("*-*/")):
        if (d / "visit.json").exists() and d.name.split("-", 1)[1] in ("relay", "own"):
            log = (d / "relay.log").read_text(errors="replace") if (d / "relay.log").exists() else ""
            visits[d.name] = steps(json.loads((d / "visit.json").read_text()), log)
            print(json.dumps({"visit": d.name, **visits[d.name]}))
    for r in sorted({k.split("-")[0] for k in visits}, key=int):
        if f"{r}-relay" in visits and f"{r}-own" in visits:
            a, b = visits[f"{r}-relay"], visits[f"{r}-own"]
            print(json.dumps({"round": int(r), "a_less_b": differences(segments(a), segments(b)),
                              "first_picture_a_less_b": a["first picture"] - b["first picture"]}))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
