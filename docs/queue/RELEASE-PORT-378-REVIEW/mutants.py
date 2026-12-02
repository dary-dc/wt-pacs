import subprocess, sys, json
src = open(sys.argv[1]).read()
M = {
 "1 no re-ask": ("for (let again = true; ; again = false)", "for (let again = false; ; again = false)"),
 "2 a refusal re-asked": ("if (!again || err.lost !== true) {", "if (!again) {"),
 "3 no stop on leaving": ("        await new Promise((r) => setTimeout(r, this.#exactRetryMs));\n        if (this.#exact !== e) return;", "        await new Promise((r) => setTimeout(r, this.#exactRetryMs));"),
 "4 re-ask without bound": ("for (let again = true; ; again = false)", "for (let again = true; ; again = true)"),
 "5 a failed check re-asked": ("        else e.failed = info.exact === false ? `not exact: ${info.reason}` : \"the exact series has no digest for this frame\";\n        break;", "        else { e.failed = info.exact === false ? `not exact: ${info.reason}` : \"the exact series has no digest for this frame\"; if (again) { again = false; e.failed = undefined; const { info: j } = await this.#askExact(i); if (j.exact === true) e.frame = { info: j, arrived: now() }; else e.failed = `not exact: ${j.reason}`; } }\n        break;"),
 "6 failed set while waiting": ("        await new Promise((r) => setTimeout(r, this.#exactRetryMs));", "        e.failed = err.message; this.repaint();\n        await new Promise((r) => setTimeout(r, this.#exactRetryMs));\n        e.failed = undefined;"),
 "7 no wait before the re-ask": ("        await new Promise((r) => setTimeout(r, this.#exactRetryMs));", ""),
}
out = []
for name, (a, b) in M.items():
    assert src.count(a) == 1, name
    open("view/controller.js", "w").write(src.replace(a, b))
    try:
        r = subprocess.run(["node", "view/controller.test.mjs"], capture_output=True, text=True, timeout=30)
        tail = (r.stdout + r.stderr).strip().splitlines()
        summ = [l for l in tail if "passed" in l][-1:] or tail[-1:]
        fails = [l[:90] for l in tail if l.startswith("FAIL")]
        res = {"mutant": name, "exit": r.returncode, "summary": summ, "fails": fails}
    except subprocess.TimeoutExpired:
        res = {"mutant": name, "exit": "timeout 30 s", "summary": ["hang"], "fails": []}
    res["killed"] = res["exit"] != 0
    out.append(res); print(json.dumps(res))
open("view/controller.js", "w").write(src)
