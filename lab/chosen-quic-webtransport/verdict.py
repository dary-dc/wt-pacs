"""Each visit of docs/app/evidence/chosen-quic-webtransport.md against the series the server served, one line a visit.
  python3 verdict.py SERIES.sbnd OUT     every OUT/<n>-<arm>/<arm>.json; exit 1 if any visit fails"""
import hashlib
import json
import re
import struct
import sys
from pathlib import Path


def served_digests(sbnd):
    data = Path(sbnd).read_bytes()
    assert data[:4] == b"SBND", "not an SBND bundle"
    _version, _metadata_len, count = struct.unpack_from("<III", data, 4)
    table = [struct.unpack_from("<QI", data, 16 + 12 * i) for i in range(count)]
    return [hashlib.sha256(data[offset:offset + length]).hexdigest() for offset, length in table]


def judge(arm, record, served):
    if arm == "wrong-pin":
        opened = any(s["opened"] for s in record["sessions"])
        return not opened and bool(record["sessions"]), {"refused": not opened}
    held = record["frames"]
    wrong = sorted(int(i) for i, f in held.items() if int(i) >= len(served) or f["sha256"] != served[int(i)])
    missing = sorted(set(range(len(served))) - {int(i) for i in held})
    ok = not wrong and not missing and not record["failures"] and not record["refusals"]
    return ok, {"exact": len(held) - len(wrong), "of": len(served), "wrong": wrong, "missing": missing}


def main(sbnd, out):
    served = served_digests(sbnd)
    passed = True
    for visit in sorted(d for d in Path(out).iterdir() if re.fullmatch(r"\d+-[a-z-]+", d.name)):
        arm = visit.name.split("-", 1)[1]
        path = visit / f"{arm}.json"
        if not path.exists():
            passed = False
            print(json.dumps({"visit": visit.name, "ok": False, "missing_record": True}))
            continue
        record = json.loads(path.read_text())
        ok, detail = judge(arm, record, served)
        passed &= ok
        print(json.dumps({"visit": visit.name, "ok": ok, **detail,
                          "sessions": record["sessions"], "events": record["events"],
                          "failures": record["failures"], "refusals": record["refusals"]}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
