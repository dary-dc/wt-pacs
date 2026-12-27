"""Each visit of docs/app/evidence/chosen-quic-raw.md against the series and the certificates the servers served, one line a visit.
  python3 verdict.py SERIES.sbnd OUT     every OUT/<n>-<arm>/<arm>.json; exit 1 if a fill, asks or wrong-cert visit fails"""
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

OBSERVED_ONLY = {"product-cert", "change"}


def served_digests(sbnd):
    data = Path(sbnd).read_bytes()
    assert data[:4] == b"SBND", "not an SBND bundle"
    _version, _metadata_len, count = struct.unpack_from("<III", data, 4)
    table = [struct.unpack_from("<QI", data, 16 + 12 * i) for i in range(count)]
    return [hashlib.sha256(data[offset:offset + length]).hexdigest() for offset, length in table]


def frames(record, served):
    held = record["frames"]
    wrong = sorted(int(i) for i, f in held.items() if int(i) >= len(served) or f["sha256"] != served[int(i)])
    missing = sorted(set(range(len(served))) - {int(i) for i in held})
    return {"exact": len(held) - len(wrong), "of": len(served), "wrong": wrong, "missing": missing}


def judge(arm, record, served, pins):
    sessions = record["sessions"]
    opened = [s for s in sessions if s["opened"]]
    if arm.removeprefix("connection-") in ("wrong-cert", "product-cert"):
        return bool(sessions) and not opened, {"refused": bool(sessions) and not opened}
    # The leaf each opened session saw is the one its server holds: the pin the app checked is the server's own.
    leaf_ok = bool(opened) and all(s.get("peer_cert_sha256") == pins.get(s.get("port"), pins.get(None)) for s in opened)
    detail = frames(record, served)
    ok = leaf_ok and not detail["wrong"] and not detail["missing"] and not record["failures"] and not record["refusals"]
    return ok, {**detail, "leaf_is_the_servers": leaf_ok}


def main(sbnd, out):
    served = served_digests(sbnd)
    plan = json.loads((Path(out) / "visit.json").read_text())
    pins = {s["port"]: s["sha256"] for s in plan["servers"].values() if s["port"]}
    pins[None] = plan["servers"]["product"]["sha256"]
    passed = True
    for visit in sorted(d for d in Path(out).iterdir() if re.fullmatch(r"\d+-[a-z-]+", d.name)):
        arm = visit.name.split("-", 1)[1]
        path = visit / f"{arm}.json"
        if not path.exists():
            passed &= arm in OBSERVED_ONLY or arm.startswith("probe-")
            print(json.dumps({"visit": visit.name, "ok": False, "missing_record": True}))
            continue
        record = json.loads(path.read_text())
        ok, detail = judge(arm, record, served, pins)
        counted = arm not in OBSERVED_ONLY and not arm.startswith("probe-")
        passed &= ok or not counted
        print(json.dumps({"visit": visit.name, "ok": ok, "counted": counted, **detail,
                          "sessions": record["sessions"], "events": record["events"],
                          "failures": record["failures"], "refusals": record["refusals"]}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
