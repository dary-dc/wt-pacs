import subprocess
P='server/src/bin/series-probe.rs'
L='let remote = if args.addr.ip().is_unspecified() { loopback } else { args.addr };'
muts=[
 ('R1 the fix reverted (dial as given)', L, 'let remote = args.addr;'),
 ('R2 always the loopback', L, 'let remote = loopback;'),
 ('R3 the loopback at port 0', '(Ipv4Addr::LOCALHOST, args.addr.port())', '(Ipv4Addr::LOCALHOST, 0)'),
 ('R4 the condition inverted', L, 'let remote = if !args.addr.ip().is_unspecified() { loopback } else { args.addr };'),
 ('R5 v4 loopback as the v6 one (families swapped)', '((Ipv4Addr::UNSPECIFIED, 0).into(), (Ipv4Addr::LOCALHOST, args.addr.port()).into())', '((Ipv4Addr::UNSPECIFIED, 0).into(), (Ipv6Addr::LOCALHOST, args.addr.port()).into())'),
 ('R6 v6 loopback written v4', '(Ipv6Addr::LOCALHOST, args.addr.port())', '(Ipv4Addr::LOCALHOST, args.addr.port())'),
]
for name,a,b in muts:
  src=open(P).read(); assert src.count(a)==1,name
  open(P,'w').write(src.replace(a,b))
  try:
    r=subprocess.run(['cargo','test','-q','-p','series-server','--test','probe'],capture_output=True,text=True,timeout=600)
  finally:
    open(P,'w').write(src)
  out=r.stdout+r.stderr
  fails=[l.split()[1] for l in out.splitlines() if l.startswith('test ') and 'FAILED' in l]
  status='KILLED' if r.returncode!=0 else 'SURVIVED'
  if 'error[' in out: status+=' (compile error)'
  print(name,'->',status,fails,flush=True)
