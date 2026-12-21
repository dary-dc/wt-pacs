import subprocess, sys, shutil
F="client/transport/downloader.js"
orig=open(F).read()
M={
 "A reset removed": ("      if (idle) redials = 0;\n", ""),
 "B every successful dial resets": ("      if (idle) redials = 0;\n", "      redials = 0;\n"),
 "C failed idle dial gives budget back": ("    } catch {\n      await sleep(deadlines.redialMs);", "    } catch {\n      if (idle) redials = 0;\n      await sleep(deadlines.redialMs);"),
 "D idle reset before each try": ("    redials += 1;\n    try {\n      await connect();\n      if (idle) redials = 0;", "    if (idle) redials = 0;\n    redials += 1;\n    try {\n      await connect();"),
 "E reset inverted (!idle)": ("      if (idle) redials = 0;\n", "      if (!idle) redials = 0;\n"),
 "F online redial only": ('addEventListener("online", networkChanged);', 'addEventListener("online", () => { if (cfg.networkChange === "redial") lost(true, { idle: true }); watch(); });'),
 "G idle decrement not reset": ("      if (idle) redials = 0;\n", "      if (idle) redials -= 1;\n"),
 "H lost default idle true": ("function lost(proved, { idle = false } = {})", "function lost(proved, { idle = true } = {})"),
 "I idle reset after reaskOwed": ("      if (idle) redials = 0;\n      reaskOwed();\n", "      reaskOwed();\n      if (idle && wanted.size === 0) redials = 0;\n"),
}
for name,(a,b) in M.items():
    assert orig.count(a)==1, name
    open(F,"w").write(orig.replace(a,b))
    try:
        r=subprocess.run(["node","client/transport/downloader.test.mjs"],capture_output=True,text=True,timeout=120)
        out=r.stdout+r.stderr
        fails=[l for l in out.splitlines() if "FAIL" in l or "fail" in l.lower()][:3]
        verdict="killed" if (r.returncode!=0 or "failed" in out.splitlines()[-1] if out.strip() else True) else "SURVIVED"
        print(f"{name}: {verdict} rc={r.returncode} | "+" / ".join(x[:160] for x in fails))
    except subprocess.TimeoutExpired:
        print(f"{name}: killed (timeout 120s)")
open(F,"w").write(orig)
