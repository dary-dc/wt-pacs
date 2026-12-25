import shutil, subprocess, sys, tempfile
from pathlib import Path
src = Path(sys.argv[1])
code = (src / "cell.py").read_text()
M = [
 ("kill before hello: terminated check removed", '    if kinds["terminated"]:\n        out["found"].add(1)\n        return out\n', ''),
 ("kill before hello: hello checked first again", '    if kinds["terminated"]:\n        out["found"].add(1)\n        return out\n    if not kinds["hello"]:\n        out["void"] = "the page never said hello"\n        return out\n', '    if not kinds["hello"]:\n        out["void"] = "the page never said hello"\n        return out\n    if kinds["terminated"]:\n        out["found"].add(1)\n        return out\n'),
 ("kill (c) row is None removed", 'if len(kinds["hello"]) > 1 or row is None:', 'if len(kinds["hello"]) > 1:'),
 ("second hello removed", 'if len(kinds["hello"]) > 1 or row is None:', 'if row is None:'),
 ("void: untaken removed", '    if untaken:\n', '    if False:\n'),
 ("void: away under 30 s removed", 'elif back and back.get("awayMs", 0) < AWAY_MS:', 'elif False:'),
 ("void: return error removed", 'if back and back.get("error"):', 'if False:'),
 ("void visits counted", 'if "void" not in v or 1 in v["found"]', 'if True'),
 ("void kill dropped", 'if "void" not in v or 1 in v["found"]', 'if "void" not in v'),
 ("return's frame owed removed", '*([back["asked"]] if back and back.get("asked") else [])', ''),
 ("back None not a freeze", 'if back is None or any(', 'if any('),
 ("paint bound x10", 'a["paintedMs"] > PAINT_MS', 'a["paintedMs"] > PAINT_MS * 10'),
 ("paint bound >=", 'a["paintedMs"] > PAINT_MS', 'a["paintedMs"] >= PAINT_MS'),
 ("freeze >", 'row["silenceMs"] >= FREEZE_MS', 'row["silenceMs"] > FREEZE_MS'),
 ("stall >", 'row["silenceMs"] >= STALL_MS', 'row["silenceMs"] > STALL_MS'),
 ("far above >=", 'ratio > FAR_ABOVE', 'ratio >= FAR_ABOVE'),
 ("as emulator <", 'ratio <= AS_EMULATOR', 'ratio < AS_EMULATOR'),
 ("decode >=", 'statistics.median(app_decode) > DECODE_MS', 'statistics.median(app_decode) >= DECODE_MS * 1.3'),
 ("ratio any series", 'series == RATIO_SERIES and ', ''),
 ("page = newest web", 'page = max(web, key=lambda r: r[2])[1]', 'page = web[-1][1]'),
 ("memory counts old pids", 'new = [r for r in rows if r[1] not in old]', 'new = rows'),
 ("not a phone reads 5-8", '    if not phone:\n        return holds', '    if False:\n        return holds'),
 ("phone = any", 'phone = all(v["device"] == "phone" for v in visits)', 'phone = any(v["device"] == "phone" for v in visits)'),
 ("phone always", 'phone = all(v["device"] == "phone" for v in visits)', 'phone = True'),
 ("verdict not passed phone", '"void" not in v or 1 in v["found"]], phone)', '"void" not in v or 1 in v["found"]])'),
 ("row 1 leads to U", '1: "a kill of the page kept: K refuted on iOS for this phone; iOS goes to no page, or waits for WebKit"', '1: "a kill of the page kept: K refuted on iOS for this phone; U next, N after it"'),
 ("row 6 leads to U", '6: "memory far above the emulator\'s: K refuted; iOS goes to no page, or waits for WebKit"', '6: "memory far above the emulator\'s: refutes \'as the emulator\'; U measured next for its memory"'),
 ("row 5 leads to U", '5: "too slow on one thread: K refuted; iOS goes to no page, or waits for WebKit (an isolated page)"', '5: "too slow on one thread: K refuted with one thread; an isolated page or U\'s native decoder"'),
 ("fill altered not row 4", 'out["found"].add(4)', 'pass'),
 ("during window ignored", 'r.get("token") == visit["token"] and during(r)', 'r.get("token") == visit["token"]'),
 ("skip overtaken: all steps owed", 'asks = [row["steps"][-1], row["jump"]', 'asks = [*row["steps"], row["jump"]'),
]
res = []
for name, a, b in M:
    n = code.count(a)
    if n != 1:
        res.append(f"NOT APPLIED ({n}) {name}"); continue
    d = Path(tempfile.mkdtemp())
    shutil.copy(src / "cell_test.py", d)
    (d / "cell.py").write_text(code.replace(a, b))
    r = subprocess.run([sys.executable, "-I", str(d / "cell_test.py")], capture_output=True, text=True)
    res.append(("killed  " if r.returncode else "SURVIVED") + " " + name)
print("\n".join(res))
