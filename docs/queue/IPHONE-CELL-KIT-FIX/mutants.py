import shutil, subprocess, sys, tempfile, pathlib
src = pathlib.Path("/home/user/wt-pacs/lab/viewer-shell/ios")
M = [
 ("kill (a) note", 'if kinds["terminated"]:', 'if False:'),
 ("kill (b) second hello", 'len(kinds["hello"]) > 1 or row is None', 'row is None'),
 ("kill (c) row never sent", 'len(kinds["hello"]) > 1 or row is None', 'len(kinds["hello"]) > 1'),
 ("hello before the kill", '    # A kill counts, never void: the shell\'s note is read before the page\'s hello.\n    if kinds["terminated"]:\n        out["found"].add(1)\n        return out\n', '' ),
 ("void: key not taken", 'if untaken:', 'if False:'),
 ("void: away under 30 s", 'elif back and back.get("awayMs", 0) < AWAY_MS:', 'elif False:'),
 ("void: return error", 'if back and back.get("error"):\n        out["void"]', 'if False:\n        out["void"]'),
 ("void visits counted", 'if "void" not in v or 1 in v["found"]', 'if True'),
 ("return's frame owed removed", '*([back["asked"]] if back and back.get("asked") else [])', ''),
 ("paint bound x10", 'FREEZE_MS, STALL_MS, PAINT_MS, DECODE_MS = 10_000, 2_000, 20_000, 500', 'FREEZE_MS, STALL_MS, PAINT_MS, DECODE_MS = 10_000, 2_000, 200_000, 500'),
 ("paint > as >=", 'a["paintedMs"] > PAINT_MS', 'a["paintedMs"] >= PAINT_MS'),
 ("newest web process", 'page = max(web, key=lambda r: r[2])[1]', 'page = web[-1][1]'),
 ("ratio on every series", 'series == RATIO_SERIES and ', ''),
 ("freeze >= as >", 'row["silenceMs"] >= FREEZE_MS', 'row["silenceMs"] > FREEZE_MS'),
 ("stall >= as >", 'row["silenceMs"] >= STALL_MS', 'row["silenceMs"] > STALL_MS'),
 ("1.50 > as >=", 'ratio > FAR_ABOVE', 'ratio >= FAR_ABOVE'),
 ("1.05 <= as <", 'ratio <= AS_EMULATOR', 'ratio < AS_EMULATOR'),
 ("rows 5-8 on a simulator", '    if not phone:\n        return holds, min(holds) if holds else None, None, app_decode\n', ''),
 ("device ignored", 'phone = all(v["device"] == "phone" for v in visits)', 'phone = True'),
 ("decode bound", 'statistics.median(app_decode) > DECODE_MS', 'statistics.median(app_decode) > 10 * DECODE_MS'),
 ("altered frame", '(p.get("inexact") or 0) > 0 or ', ''),
 ("read-back off", 'or (b.get("worst") or 0) > 0', ''),
 ("overtaken step frozen", 'asks = [row["steps"][-1], row["jump"]', 'asks = [*row["steps"], row["jump"]'),
 ("old processes counted", 'new = [r for r in rows if r[1] not in old]', 'new = rows'),
 ("restored tab hello", 'and during(r)]', ']'),
]
code = (src / "cell.py").read_text()
fails = 0
for name, a, b in M:
    assert code.count(a) == 1, name
    d = pathlib.Path(tempfile.mkdtemp())
    shutil.copy(src / "cell_test.py", d)
    (d / "cell.py").write_text(code.replace(a, b))
    r = subprocess.run([sys.executable, "-W", "ignore", str(d / "cell_test.py")], capture_output=True, text=True)
    killed = r.returncode != 0
    fails += not killed
    print(("killed  " if killed else "SURVIVED"), name)
print(f"{len(M) - fails} of {len(M)} killed")
