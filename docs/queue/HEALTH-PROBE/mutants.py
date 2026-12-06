import subprocess,sys
S='server/src/transport/server.rs'; P='server/src/bin/series-probe.rs'
muts=[
 ('M1 probe ALPN not offered', S, 'tls.alpn_protocols.extend([NATIVE_ALPN.to_vec(), PROBE_ALPN.to_vec()]);', 'tls.alpn_protocols.extend([NATIVE_ALPN.to_vec()]);'),
 ('M2 probe branch removed (WT path answers)', S, 'if alpn.as_deref() == Some(PROBE_ALPN) {', 'if false {'),
 ('M3 probe passes without a handshake', P, '    let leaf = Certificate::load_pemfile', '    if true { return Ok(()); }\n    let leaf = Certificate::load_pemfile'),
 ('M4 verifier trusts any leaf', P, 'if end_entity.as_ref() == self.der {', 'if true {'),
 ('M5 no timeout', P, 'match tokio::time::timeout(Duration::from_millis(args.timeout_ms), answered).await {', 'match Ok::<_, ()>(answered.await) {'),
 ('M6 server closes before the handshake ends', S, 'connecting.await.context("probe")?.close(quinn::VarInt::from_u32(0), b"");', 'drop(connecting);'),
]
for name,f,a,b in muts:
  src=open(f).read(); assert src.count(a)==1,name
  open(f,'w').write(src.replace(a,b))
  r=subprocess.run(['cargo','test','-q','-p','series-server','--test','probe'],capture_output=True,text=True,timeout=600)
  open(f,'w').write(src)
  out=r.stdout+r.stderr
  fails=[l for l in out.splitlines() if l.startswith('test ') and 'FAILED' in l]
  status='KILLED' if r.returncode!=0 else 'SURVIVED'
  if 'error[' in out: status+=' (compile error)'
  print(name,'->',status,[l.split()[1] for l in fails])
