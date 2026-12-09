import subprocess,sys,os
os.chdir(sys.argv[1] if len(sys.argv) > 1 else '.')  # a checkout of claude/v0-simplify-client
M=[
 ("M1 never native","client/decode/av1-frame.js","else if (!payload.split && f.components","else if (false && !payload.split && f.components"),
 ("M2 native for signed","client/decode/av1-frame.js","!f.offset && !f.signed &&","!f.offset &&"),
 ("M3 native for offset","client/decode/av1-frame.js","!f.offset && !f.signed &&","!f.signed &&"),
 ("M4 native for split","client/decode/av1-frame.js","else if (!payload.split && f.comp","else if (f.comp"),
 ("M5 copyRows range max off by one","client/decode/av1-frame.js","range.max = Math.max(range.max, max);","range.max = Math.max(range.max, max + 1);"),
 ("M6 copyRows ignores stride","client/decode/av1-frame.js","function copyRows(f, { width, height, planes: [{ heap, offset, stride }] }) {","function copyRows(f, { width, height, planes: [{ heap, offset, stride: _s }] }) {\n  const stride = width;"),
 ("M7 one shared copy buffer","client/decode/av1-webcodecs.js","  const buf = new ArrayBuffer(size);","  const buf = (globalThis.__kb ??= new ArrayBuffer(4096));"),
 ("M8 buffer reused when it fits","client/decode/av1-webcodecs.js","  const buf = new ArrayBuffer(size);","  const buf = globalThis.__kb?.byteLength >= size ? globalThis.__kb : (globalThis.__kb = new ArrayBuffer(size));"),
]
for name,f,a,b in M:
    src=open(f).read()
    assert src.count(a)==1,(name,src.count(a))
    open(f,'w').write(src.replace(a,b))
    r=subprocess.run(['node','client/decode/av1.test.mjs'],capture_output=True,text=True)
    open(f,'w').write(src)
    out=(r.stdout+r.stderr).strip().splitlines()
    fails=[l for l in out if 'FAIL' in l or 'not ok' in l.lower()]
    print(f"{name}: exit {r.returncode}; last: {out[-1][:160] if out else ''}; fail lines {len(fails)}: {[x[:140] for x in fails[:3]]}")
