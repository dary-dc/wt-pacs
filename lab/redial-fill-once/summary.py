"""Per arm: bytes read for each byte needed, the frames read twice, the dials. docs/client/evidence/a-run-waiting-on-a-dial.md

    python3 lab/redial-fill-once/summary.py rows.jsonl
"""
import json
import statistics
import sys


def main(path):
    rows = [json.loads(line) for line in open(path) if line.strip()]
    for arm in ("rel", "fix"):
        mine = [r for r in rows if r["arm"] == arm]
        kept = [r for r in mine if "sentPerNeeded" in r and r["served"] and not r["relayVoid"] and r["dialsAfter"] == 1]
        ratios = sorted(r["sentPerNeeded"] for r in kept)
        twice = sum(1 for r in kept if len(r["frames"]) != len(set(r["frames"])))
        if not ratios:
            print(f"{arm}: no kept try of {len(mine)}")
            continue
        print(f"{arm}: {len(kept)} of {len(mine)} kept; sent per needed median {statistics.median(ratios):.3f}, "
              f"min {ratios[0]:.3f}, max {ratios[-1]:.3f}; tries with a frame posted twice {twice}")


if __name__ == "__main__":
    main(sys.argv[1])
