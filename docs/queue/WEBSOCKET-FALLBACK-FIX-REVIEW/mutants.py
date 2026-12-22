import subprocess, sys
src = open('/tmp/claude-0/new.js').read()
P = 'client/transport/downloader.js'
muts = {
 "m1 !idle guard dropped": ("if (proved && !idle && cfg.fallback", "if (proved && cfg.fallback"),
 "probe never run": ("  if (first && overWebSocket) void probe(host, webTransport);\n", ""),
 "probe on every WebSocket dial (not first only)": ("if (first && overWebSocket) void probe", "if (overWebSocket) void probe"),
 "probe on every first dial (WebTransport too)": ("if (first && overWebSocket) void probe", "if (first) void probe"),
 "probe never forgets": ("if (reached) await remember(host, false);", ""),
 "probe forgets always": ("if (reached) await remember(host, false);", "await remember(host, false);"),
 "probe session not closed": ("reached?.close();", ""),
 "probe over the WebSocket carrier": ("void probe(host, webTransport)", "void probe(host, cfg.fallback)"),
 "fallback not remembered": ("if (first) void remember(host, overWebSocket);", ""),
 "fallback remembered on re-dials": ("if (first) void remember(host, overWebSocket);", "void remember(host, overWebSocket);"),
 "probe only in the fallback branch (not from memory)": ("  if (first && overWebSocket) void probe(host, webTransport);\n", "", ),
}
# the last mutant: move probe into catch
muts["probe only in the fallback branch (not from memory)"] = ("    if (first) void remember(host, overWebSocket);\n  }\n  if (first && overWebSocket) void probe(host, webTransport);", "    if (first) void remember(host, overWebSocket);\n    if (first && overWebSocket) void probe(host, webTransport);\n  }")
for name,(a,b) in muts.items():
    assert src.count(a)==1, name
    open(P,'w').write(src.replace(a,b))
    r = subprocess.run(['node','client/transport/downloader.test.mjs'],capture_output=True,text=True,timeout=600)
    fails=[l for l in (r.stdout+r.stderr).splitlines() if l.startswith('FAIL')]
    print(('caught' if r.returncode else 'SURVIVES'), '|', name, '|', fails[:2])
open(P,'w').write(src)
