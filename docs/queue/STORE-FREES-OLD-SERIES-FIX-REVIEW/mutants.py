import subprocess, sys
p = "client/transport/cache.js"
src = open(p).read()
M = {
 "manifest-not-freeing": ("    await freeing(root, name, async () => {\n      const out", "    await (async () => {\n      const out"),
 "recent-not-freeing": ("await freeing(root, name, last).catch", "await last().catch"),
 "unlisted-last": ("recent.indexOf(a) - recent.indexOf(b)", "(recent.indexOf(a) + 1 || 1e9) - (recent.indexOf(b) + 1 || 1e9)"),
 "one-free-per-write": ("      if (!full(e) || !(await freeOldest(root, own).catch(() => false))) throw e;\n    }\n  }\n}", "      if (!full(e) || !(await freeOldest(root, own).catch(() => false))) throw e;\n      return await write();\n    }\n  }\n}"),
 "own-freed": ("if (name !== own) others.push(name)", "others.push(name)"),
 "recent-not-reread-on-retry": ("  const last = async () => saveRecent(root, [...(await readRecent(root)).filter((n) => n !== name), name]);", "  const prev = await readRecent(root);\n  const last = async () => saveRecent(root, [...prev.filter((n) => n !== name), name]);"),
 "order-by-creation": ("const [oldest] = others.sort((a, b) => recent.indexOf(a) - recent.indexOf(b));", "const [oldest] = others;"),
}
# the fix mutant for manifest needs closing paren change too
for k,(a,b) in M.items():
    assert src.count(a)==1, k
    s = src.replace(a,b)
    if k=="manifest-not-freeing":
        s = s.replace("      await out.close();\n    });\n  }\n  for await", "      await out.close();\n    })();\n  }\n  for await")
    open(p,"w").write(s)
    r = subprocess.run(["node","client/transport/cache.test.mjs"],capture_output=True,text=True)
    fails=[l for l in r.stdout.splitlines()+r.stderr.splitlines() if l.startswith("FAIL") or "Error" in l]
    print(k, "rc",r.returncode, len(fails), "|", "; ".join(fails)[:300])
open(p,"w").write(src)
