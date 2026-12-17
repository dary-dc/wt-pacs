import subprocess, sys
p="docs/queue/ledger.py"; src=open(p).read()
M=[("and not args.leave_waiting",""),
   ('not in ("done", "blocked")','not in ("done",)'),
   ("(?<![\\w-])",""),
   ("if t >= now]","if True]"),
   ('if args.state == "blocked" and','if True and'),
   ('[^|]*\\|[^|]*\\|([^|]*)\\|", line)','[^|]*\\|([^|]*)\\|", line)'),
   ("for q in open_queues(rev, now):","for q in open_queues(rev, now)[:1]:"),
   ("        if waiting:\n","        if False:\n"),
   (" done\\b\")"," done\")")]
out=[]
for i,(a,b) in enumerate(M,1):
    assert src.count(a)==1,(i,a)
    open(p,"w").write(src.replace(a,b))
    r=subprocess.run([sys.executable,"-I","docs/queue/ledger_test.py"],capture_output=True,text=True)
    out.append(f"M{i} {'killed' if r.returncode else 'SURVIVED'}: {a!r} -> {b!r}")
open(p,"w").write(src)
print("\n".join(out))
