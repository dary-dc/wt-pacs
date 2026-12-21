import subprocess, pathlib, os, sys
sys.path.insert(0, os.path.dirname(__file__))
S = os.path.dirname(os.path.abspath(__file__))
src = open(f"{S}/mut.py").read().split("sel = ")[0]
exec(src)
plan = [("X3 source moved before the dial (m2 undone)", "reconnect-os-pace-b-late-35"),
        ("X7 udp_rx added on a failed dial too (m3)", "reconnect-os-pace-b-late-35"),
        ("X5 send error is never a change", "migrate-stall-pace"),
        ("X9 none binds the route's source", "none-os-pace")]
for name, cell in plan:
    f, a, b = M[name]
    p = pathlib.Path("switch-client")/f
    s = p.read_text()
    s2 = s.replace("bind(bound, 0, socket_events.clone())", "bind(source, 0, socket_events.clone())") if name.startswith("X9") else s.replace(a, b)
    p.write_text(s2)
    try:
        subprocess.run(["cargo","build","-q","-p","switch-client"], check=True, capture_output=True)
        tag = name.split()[0]
        r = subprocess.run([f"{S}/emu.sh"], env={**os.environ, "ONLY": cell, "OUTROOT": f"{S}/emu-{tag}"}, capture_output=True, text=True)
        rows = f"{S}/emu-{tag}/{cell}/rows.tsv"
        ch = [l.split("\t")[4].strip() for l in open(rows) if l.split("\t")[1] in ("change","error")]
        print(f"{name} on {cell}: {r.stdout.strip()} | {ch[:4]}", flush=True)
    finally:
        p.write_text(s)
subprocess.run(["cargo","build","-q","-p","switch-client"], check=True, capture_output=True)
