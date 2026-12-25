"""B1's uncounted pair, read only for what was owed at the loss: trial_read.py ROWS LAB_PHONE_DIR. No wait or recovery is shown."""
import json, sys
sys.path[:0] = [sys.argv[2], sys.argv[2] + "/../devices"]
import viewer_cells as v


def verdict(row):
    """GO: nearby's loss found frames owed. STOP: it found none. ASK: the open cannot say."""
    if row is None or not row["ok"]: return "ASK", "nearby's open failed or is missing"
    why = v.void(row)
    if why is None: return "GO", f"frames owed at the loss, at least {v.owed_at_least(*v.around_loss(row))}"
    return ("STOP" if why == "no frame surely owed" else "ASK"), why


if __name__ == "__main__":
    rows = [json.loads(l) for l in open(sys.argv[1])]
    by = {r["arm"]: r for r in rows if r.get("kind") == "open" and r["cell"] == "O"}
    print(*verdict(by.get("nearby")), sep=": ")
    if "on-demand" in by: print("on demand (does not decide):", verdict(by["on-demand"])[1])
