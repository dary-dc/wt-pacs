import subprocess
f='server/src/transport/server.rs'
A='''    tls.alpn_protocols.push(PROBE_ALPN.to_vec());
    if config.raw_quic {
        tls.alpn_protocols.push(NATIVE_ALPN.to_vec());
    }
'''
M=[('merge: the probe ALPN only under --raw-quic', A, '''    if config.raw_quic {
        tls.alpn_protocols.push(PROBE_ALPN.to_vec());
        tls.alpn_protocols.push(NATIVE_ALPN.to_vec());
    }
''', 'cargo test -q -p series-server --test probe'),
('merge: the native ALPN always (native-off undone)', A, '''    tls.alpn_protocols.push(PROBE_ALPN.to_vec());
    tls.alpn_protocols.push(NATIVE_ALPN.to_vec());
''', 'cargo test -q -p series-server --lib the_default_server_refuses_the_native_alpn'),
('merge: the probe ALPN never offered', A, '''    if config.raw_quic {
        tls.alpn_protocols.push(NATIVE_ALPN.to_vec());
    }
''', 'cargo test -q -p series-server --test probe')]
for name,a,b,cmd in M:
  s=open(f).read(); assert s.count(a)==1
  open(f,'w').write(s.replace(a,b))
  try: r=subprocess.run(cmd,shell=True,capture_output=True,text=True,timeout=1500)
  finally: open(f,'w').write(s)
  out=r.stdout+r.stderr
  fails=[l.split()[1] for l in out.splitlines() if l.startswith('test ') and 'FAILED' in l]
  st='KILLED' if r.returncode else 'SURVIVED'
  if 'error[' in out: st+=' (compile error)'
  print(f"{name:52s} {st} {fails}",flush=True)
