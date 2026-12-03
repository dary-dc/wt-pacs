import subprocess, sys, pathlib
p = pathlib.Path("client/view/controller.js"); src = p.read_text()
skip = "    if (k !== whole && this.store.has(whole)) return void (this.#count(f.info), f.ack?.());\n"
drop = "    if (k === whole && k !== i) this.store.drop(i);\n"
race = "return this.#level ? Promise.race([this.store.arrival(c), this.store.arrival(this.#whole(c))]) : this.store.arrival(c);"
muts = {
 "M1 no skip": (skip, ""),
 "M2 no drop-before-put": (drop, ""),
 "M3 skip not counted": (skip, skip.replace("this.#count(f.info), ", "")),
 "M4 step waits on its level picture only": (race, "return this.store.arrival(c);"),
 "M5 drop after the put": (drop + "    const info", "    const info"),
 "M6 skip always put (has->false)": ("this.store.has(whole)) return", "false) return"),
}
for name, (a, b) in muts.items():
    assert src.count(a) == 1, name
    m = src.replace(a, b)
    if name.startswith("M5"):
        m = m.replace("    this.store.put(k, { info, arrived: now() }, f.ack);\n", "    this.store.put(k, { info, arrived: now() }, f.ack);\n" + drop)
    p.write_text(m)
    out = []
    for t in ["client/view/controller.test.mjs", "client/view/race.test.mjs"]:
        r = subprocess.run(["node", "--test-reporter=tap", "--test", t] if "race" in t else ["node", t], capture_output=True, text=True, timeout=60)
        lines = (r.stdout + r.stderr).splitlines()
        fails = [l for l in lines if l.startswith("not ok") or "FAIL" in l or "✗" in l or "passed" in l]
        out.append(f"{t.split('/')[-1]} exit={r.returncode} " + " | ".join(fails[:6]))
    print(name, "::", " ;; ".join(out))
p.write_text(src)
