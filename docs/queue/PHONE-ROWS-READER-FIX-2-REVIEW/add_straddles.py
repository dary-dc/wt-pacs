"""Adds phone.py's own straddled() to each fill cycle of to_phone.py's directory, as phone.py logs it. Run: add_straddles.py DIR SWITCH_CLIENT"""
import json, sys
from pathlib import Path
d = Path(sys.argv[1]); sys.path[:0] = [sys.argv[2], str(Path(sys.argv[2]).parent / "devices")]
import phone
cs = [json.loads(l) for l in (d / "rounds.jsonl").read_text().splitlines()]
for c in cs:
    c["straddles"] = phone.straddled((d / c["rows"]).read_text()) if c["ask"] == "fill" else None
(d / "rounds.jsonl").write_text("".join(json.dumps(c) + "\n" for c in cs))
