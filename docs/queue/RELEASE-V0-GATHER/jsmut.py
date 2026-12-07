import subprocess,sys
M=[
 ('client/view/controller.js','outage R1: the timer never cleared','this.#rewant = setTimeout(() => ((this.#rewant = null), this.store.want','this.#rewant = setTimeout(() => ((0), this.store.want','node client/view/controller.test.mjs'),
 ('client/view/controller.js','exact-failed-blocked: the gate removed','    if (f.info.exact === false) return this.#failedCheck(k, f);\n','','node client/view/controller.test.mjs'),
 ('client/view/controller.js','merge: a failed check withheld without its flag','    this.#failedChecks.add(k);\n','','node client/view/controller.test.mjs'),
 ('client/view/controller.js','merge: a lost frame withheld (parent rule)','    if (lost) {\n      this.store.lost(i);','    if (false) {\n      this.store.lost(i);','node client/view/controller.test.mjs'),
 ('client/transport/downloader.js','group-hold-loss: the parent line','(records.has(d.next) || order.has(d.next))','records.has(d.next)','node client/transport/downloader.test.mjs'),
]
for f,name,a,b,cmd in M:
  s=open(f).read(); assert s.count(a)==1,name
  open(f,'w').write(s.replace(a,b))
  try: r=subprocess.run(cmd,shell=True,capture_output=True,text=True,timeout=900)
  finally: open(f,'w').write(s)
  out=r.stdout+r.stderr
  fails=[l.strip()[:110] for l in out.splitlines() if 'FAIL' in l or 'not ok' in l][:2]
  print(f"{name:52s} {'KILLED' if r.returncode else 'SURVIVED'} {fails}",flush=True)
