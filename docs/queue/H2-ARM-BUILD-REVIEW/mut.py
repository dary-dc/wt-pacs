import subprocess, sys, pathlib
M = [
 ("lab/net-client/h2_read.py", "elif not 1.5 <= h <= 2.5:", "elif not 0.5 <= h <= 2.5:", "SC2 H band widened to 0.5-2.5"),
 ("lab/net-client/h2_read.py", "if shown and shown != {want}:", "if False:", "SC3 socket controller unchecked"),
 ("lab/net-client/h2_read.py", "if b - a > gap_ms)", "if b - a > 0)", "stall counts every gap"),
 ("lab/net-client/h2_read.py", "b[\"start\"] + margin_ms <= r[\"t0\"] and r[\"t1\"] <= b[\"end\"] - margin_ms", "b[\"start\"] <= r[\"t0\"] and r[\"t1\"] <= b[\"end\"]", "placement margin dropped"),
 ("lab/net-client/h2_read.py", "if job[\"ssthresh_save\"] == 0:", "if job[\"ssthresh_save\"] == 2:", "ssthresh 0 not voiding"),
 ("lab/net-client/h2_read.py", "(not rtt or rtt < job[\"clean_rtt\"] + 90)", "(not rtt or rtt < job[\"clean_rtt\"] + 0)", "far-40 bound 0 ms"),
 ("lab/net-client/h2_read.py", "if ratio is None or ratio[0] + 1 > 0.7:", "if ratio is not None and ratio[0] + 1 > 0.7:", "SC5 passes with no reading"),
 ("lab/net-client/h2_read.py", "values(rows, \"K1\", \"HH\", \"K1\", \"ms\", (\"cubic\",)), values(rows, \"K1\", \"H\", \"K1\", \"ms\", (\"cubic\",)))", "values(rows, \"K1\", \"H\", \"K1\", \"ms\", (\"cubic\",)), values(rows, \"K1\", \"H\", \"K1\", \"ms\", (\"cubic\",)))", "floor's A/A H÷H"),
 ("lab/net-client/h2_read.py", "paired(values(rows, cell, \"S\", key, field, (\"stock\",)), values(rows, cell, \"W\", key, field, (\"stock\",)))", "paired(values(rows, cell, \"S\", key, field, (\"stock\",)), values(rows, cell, \"S\", key, field, (\"stock\",)))", "S-stock base S"),
 ("lab/host/h2.py", "if kind == \"stock\" or b and blocks(profile)[b - 1] == \"stock\":", "if kind == \"stock\":", "tuned config not restored after stock"),
 ("lab/host/h2.py", "h3.reload(host.conf, config(kind == \"stock\"))", "h3.reload(host.conf, config(True))", "always stock config"),
 ("lab/host/h2.py", "            Path(self.results, f\"seg-{segment}-{name}-qdisc.txt\").write_text(self.helper_run(\"show\").split(\"\\n\\n\")[0])\n", "", "qdisc not kept"),
 ("lab/host/h2.py", "LOG_FORMAT_H2 = \"\"\"log_format h3 '$msec $remote_addr $server_protocol $ssl_protocol", "LOG_FORMAT_H2 = \"\"\"log_format h3 '$msec $remote_addr $server_protocol", "TLS version not logged"),
 ("lab/net-client/h3-cells.mjs", "&& segment.kind !== \"stock\"", "", "K3 in stock blocks"),
 ("lab/net-client/h3-cells.mjs", ".sort((a, b) => a - b)", "", "arrivals unsorted"),
]
tests = {"lab/net-client/h2_read.py": ["python3", "lab/net-client/h2_read_test.py"], "lab/host/h2.py": ["python3", "lab/host/h2_test.py"],
         "lab/net-client/h3-cells.mjs": ["node", "--test", "lab/net-client/h3.test.mjs"]}
for f, a, b, why in M:
    p = pathlib.Path(f); orig = p.read_text()
    if orig.count(a) != 1: print(f"NOT APPLIED ({orig.count(a)}) {why}"); continue
    p.write_text(orig.replace(a, b))
    r = subprocess.run(tests[f], capture_output=True, text=True)
    p.write_text(orig)
    print(("killed  " if r.returncode else "SURVIVED") + f"  {f.split('/')[-1]}: {why}")
