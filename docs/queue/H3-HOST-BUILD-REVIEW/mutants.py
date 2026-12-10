import subprocess, sys, pathlib
root = pathlib.Path("/home/user/h3b")
M = [
 ("lab/net-client/h3_read.py", '"C1x": (("C1", "Sf", "C1x", "ms"), ("C1", "C1x", "ms"), "C2r")', '"C1x": (("C1", "Sf", "C1x", "ms"), ("C1", "C1x", "ms"), "C1x")', "py"),
 ("lab/net-client/h3_read.py", 'if lo > m:', 'if lo > 0:', "py"),
 ("lab/net-client/h3_read.py", 'return [x[r] / w[r] for r in rounds]', 'return [w[r] / x[r] for r in rounds]', "py"),
 ("lab/net-client/h3_read.py", 'if "void" not in reading and "void" not in r else None', 'if "void" not in reading else None', "py"),
 ("lab/net-client/h3_read.py", '"C2f": (("C2", "Sf", "C2f", "ms"), ("C2", "C2r", "ms"), "C2r")', '"C2f": (("C2", "Sf", "C2f", "ms"), ("C2", "C2a", "ms"), "C2r")', "py"),
 ("lab/net-client/h3_read.py", 'verdicts.append(next((v for v in got if v in ("tie", "S better")),', 'verdicts.append(next((v for v in got[:1] if v in ("tie", "S better")),', "py"),
 ("lab/net-client/h3_read.py", 'meds[int(0.975 * RESAMPLES) - 1]', 'meds[int(0.5 * RESAMPLES)]', "py"),
 ("lab/net-client/h3-cells.mjs", 'frame0Ms: frames[0].at - ask', 'frame0Ms: frames.at(-1).at - ask', "js"),
 ("lab/net-client/h3-cells.mjs", 'end: f.offset + f.length - base', 'end: f.offset + f.length - base - 1', "js"),
 ("lab/net-client/h3-cells.mjs", 'C2: ["W", "WW", "Sr", "Sf"]', 'C2: ["W", "Sr", "Sf"]', "js"),
 ("lab/net-client/netlog.mjs", 'if (!page?.h3) return "the page itself not on h3";', '', "js"),
 ("lab/net-client/netlog.mjs", '/ 200\\b/.test(r.status ?? "") && r.contentLength === size', 'r.contentLength === size', "js"),
 ("lab/net-client/netlog.mjs", 'if (e.type === "URL_REQUEST_JOB_FILTERED_BYTES_READ") r.lastByteAt = e.at;', 'if (e.type === "URL_REQUEST_JOB_FILTERED_BYTES_READ" && r.lastByteAt == null) r.lastByteAt = e.at;', "js"),
 ("lab/net-client/netlog.mjs", 'r.range = header(e.params.headers, "range");', '', "js"),
 ("lab/host/h3.py", 'quic_gso on;', 'quic_gso off;', "host"),
 ("lab/host/h3.py", 'listen 4434 quic reuseport;', 'listen 4434 quic;', "host"),
 ("lab/host/h3.py", 'frames.append({"offset": at, "length": length, "sha256": sha(data)})', 'frames.append({"offset": at, "length": length, "sha256": sha(data[:-1])})', "host"),
 ("lab/host/h3.py", 'add_header Alt-Svc', '#add_header Alt-Svc', "host"),
 ("lab/host/h3.py", 'add_header Timing-Allow-Origin * always;', '', "host"),
 ("lab/host/h3.py", 'docker("rm", "-f", NAME, check=False)\n            log', 'log', "host"),
]
tests = {"py": ["python3", "lab/net-client/h3_read_test.py"], "js": ["node", "lab/net-client/h3.test.mjs"], "host": ["python3", "lab/host/h3_test.py"]}
for f, a, b, t in M:
    p = root / f; src = p.read_text()
    if src.count(a) != 1: print("NOMATCH", f, a[:60]); continue
    p.write_text(src.replace(a, b))
    try:
        r = subprocess.run(tests[t], cwd=root, capture_output=True, text=True, timeout=300)
        print("killed " if r.returncode else "SURVIVED", f, "|", a[:70], "->", b[:50])
    finally:
        p.write_text(src)
