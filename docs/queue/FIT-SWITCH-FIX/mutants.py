import subprocess, sys, os
R='ROOT'
env=dict(os.environ, CARGO_TARGET_DIR='target', NODE_PATH=subprocess.check_output('npm root -g',shell=True,text=True).strip())
U={'lvl':'node client/decode/level.test.mjs','dl':'node client/transport/downloader.test.mjs','ct':'node client/view/controller.test.mjs',
   'pair':'node client/viewer/pair.test.mjs','scr':'node client/viewer/screen.test.mjs','web':'node client/viewer/level-check.mjs'}
M=[
('M1 no level','client/decode/htj2k.js','const level = levels && unit?.index < levels.frames ? levels.level : 0;','const level = 0;','lvl'),
('M2 every entry at the level','client/decode/htj2k.js','const level = levels && unit?.index < levels.frames ? levels.level : 0;','const level = levels ? levels.level : 0;','lvl'),
('M3 witness rounding','client/decode/level.test.mjs','x[2 * k] + ((hi(k - 1) + hi(k) + 2) >> 2)','x[2 * k] + ((hi(k - 1) + hi(k)) >> 2)','lvl'),
('D1 no join','client/transport/downloader.js','landed(index, joined(index - F, frame), since)','landed(index, frame, since)','dl'),
('D2 no parking','client/transport/downloader.js','prefixes.has(index - F) ? landed','true ? landed','dl'),
('D3 prefix not copied','client/transport/downloader.js','const prefix = frame.bytes.slice();','const prefix = frame.bytes;','dl'),
('D4 prefix dropped after its join','client/transport/downloader.js','  session?.releaseWireBuffer(rest.bytes.buffer);\n  return { ...rest, bytes };','  session?.releaseWireBuffer(rest.bytes.buffer);\n  prefixes.delete(i);\n  return { ...rest, bytes };','dl'),
('D5 a prefix read from the cache not kept','client/transport/downloader.js','    return void (prefix && prefixed(index, prefix));','    return;','dl'),
('C1 interleaved want','client/view/controller.js','return [...levels, ...order.map((i) => this.#whole(i))];','return order.flatMap((i) => (levels.includes(i) ? [i, this.#whole(i)] : [this.#whole(i)]));','ct'),
('C2 the level picture kept and shown first','client/view/controller.js','this.store.get(this.#whole(i)) || this.store.get(i)','this.store.get(i) || this.store.get(this.#whole(i))','ct'),
('C3 a level picture counts toward the fill','client/view/controller.js','.filter((k) => k === this.#whole(k % this.#n) && this.store.has(k))','.filter((k) => this.store.has(k))','ct'),
('C4 rank by key','client/view/store.js','const rank = (k) => 2 * Math.abs((k % this.#n) - this.near) + (k % this.#n < this.near);','const rank = (k) => 2 * Math.abs(k - this.near) + (k < this.near);','ct'),
('C5 a level picture is no first picture','client/view/controller.js','(f.info.exact === true || level)','f.info.exact === true','ct'),
('C6 a level picture after its whole kept','client/view/controller.js','    if (k !== whole && this.store.has(whole)) this.store.drop(k);\n','','ct'),
('C7 a whole keeps its level picture','client/view/controller.js','    if (k === whole && k !== i) this.store.drop(i);\n','','ct'),
('P1 the smaller shrink','client/viewer/pair.js','const shrink = Math.max(','const shrink = Math.min(','pair'),
('P2 strict','client/viewer/pair.js','2 ** level <= shrink','2 ** level < shrink','pair'),
('P3 one id','client/viewer/pair.js','`${p.id}-level`','p.id','pair'),
('S1 no level mark','client/viewer/screen.js','s.level ? { className: "level", text: `resolution preview · level ${s.level}` }\n  : ','','scr'),
('E1 the downloader not told','client/viewer/viewer.js','  ...(levels && { levels }),\n','','web'),
('E2 never the level','client/viewer/viewer.js','if (!levelOn(m, screen, level)) return','if (true) return','web'),
('E3 the decoder not told','client/viewer/viewer.js',': { ...(await builds.openjph), levels });',': await builds.openjph);','web'),
('E4 the cache not read','client/transport/downloader.js','  if (!cache?.has(index) || records.has(index)) return false;','  return false;','web'),
('E5 window v0 not refused under level','client/viewer/viewer.js','  if (keepAhead) throw new Error("refused: window v0 under delivery level — window v0 is not built for a level series");\n','','web'),
]
only=sys.argv[1:]
for name,f,a,b,t in M:
    if only and not any(name.startswith(o) for o in only): continue
    p=os.path.join(R,f); s=open(p).read()
    if s.count(a)!=1: print(f'== {name}: PATTERN {s.count(a)}'); continue
    open(p,'w').write(s.replace(a,b))
    try:
        r=subprocess.run(U[t],shell=True,cwd=R,env=env,capture_output=True,text=True,timeout=600)
        out=(r.stdout+r.stderr).strip().splitlines()
        fails=[l for l in out if 'FAIL' in l or 'Error' in l or 'level check:' in l][:3]
        print(f'== {name} ({U[t]}): exit {r.returncode} -> {"KILLED" if r.returncode else "SURVIVED"}')
        for l in fails: print('   '+l[:220])
    finally:
        open(p,'w').write(s)
    sys.stdout.flush()
