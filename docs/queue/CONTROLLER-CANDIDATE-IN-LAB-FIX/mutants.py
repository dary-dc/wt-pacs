import subprocess,sys
F='/home/user/wt-pacs/server/src/transport/bounded_classify.rs'
orig=open(F).read()
M=[
("ceiling removed",".clamp(Duration::from_millis(4), Duration::from_millis(16))",".max(Duration::from_millis(4))"),
("ceiling 32 ms","Duration::from_millis(16))","Duration::from_millis(32))"),
("no 4 ms floor",".clamp(Duration::from_millis(4), Duration::from_millis(16))",".min(Duration::from_millis(16))"),
("fixed 10 ms q*","(min_rtt / 8).clamp(Duration::from_millis(4), Duration::from_millis(16))","Duration::from_millis(10)"),
("q* = min/4","(min_rtt / 8)","(min_rtt / 4)"),
("fixed 16 ms q*","(min_rtt / 8).clamp(Duration::from_millis(4), Duration::from_millis(16))","Duration::from_millis(16)"),
]
try:
  for name,a,b in M:
    assert orig.count(a)==1,(name,orig.count(a))
    open(F,'w').write(orig.replace(a,b))
    r=subprocess.run(['cargo','test','--features','lab-levers','-q','--lib','--','bounded_classify','tuning::'],cwd='/home/user/wt-pacs/server',capture_output=True,text=True)
    out=r.stdout+r.stderr
    fails=sorted({l.strip().split('::')[-1] for l in out.splitlines() if l.startswith('    ') and '::tests::' in l and ' ' not in l.strip()})
    st='caught' if r.returncode!=0 else 'SURVIVED'
    if r.returncode!=0 and not fails: st='build error' if 'error[' in out else 'caught?'
    print(f"{name} | {st} | {' '.join(fails)}",flush=True)
finally:
  open(F,'w').write(orig)
