"""The bw_estimation tests on the patched crate, on earlier updates and on mutants; the file is restored after.

python3 -I mutants.py CRATE_DIR PUBLISHED_FILE PER_FRAME_PATCH SEND_INTERVAL_PATCH
CRATE_DIR: crates.io quinn-proto 0.11.19 with scripts/patch_crate.sh; PUBLISHED_FILE: its bw_estimation.rs as published;
the two patches: the earlier updates, each applied to PUBLISHED_FILE (their own tests replaced by the current ones).
"""
import subprocess, sys, tempfile
crate, published, per_frame, send_interval = sys.argv[1:5]
f = f"{crate}/src/congestion/bbr/bw_estimation.rs"
good = open(f).read()
tests = good[good.index("#[cfg(test)]"):]
def body(src):
    return src[:src.index("#[cfg(test)]")] if "#[cfg(test)]" in src else src.rstrip("\n") + "\n\n"
def patched(p):
    with tempfile.NamedTemporaryFile("r", suffix=".rs") as out:
        subprocess.run(["patch", "-s", "-o", out.name, published, p], check=True)
        return body(open(out.name).read()) + tests
ALT = {
  "published per-packet update": body(open(published).read()) + tests,
  "per-frame ack rate (as at 5f37568098)": patched(per_frame),
  "per-frame ack rate over the longer of the frame's ack and send intervals (plan step 1, add8c70b91)": patched(send_interval),
}
M = {
  "D1 the ack interval alone": [("send_elapsed.max(ack_elapsed)", "ack_elapsed")],
  "D2 the send interval alone": [("send_elapsed.max(ack_elapsed)", "send_elapsed")],
  "D3 the shorter interval, not the longer": [("send_elapsed.max(ack_elapsed)", "send_elapsed.min(ack_elapsed)")],
  "D4 the delivered count from zero, not from the snapshot": [("self.total_acked - p.total_acked,", "self.total_acked,")],
  "D5 the newest-delivered check removed": [("        if self.newest_acked_sent_time.is_some_and(|newest| sent < newest) {\n            return;\n        }\n", "")],
  "D6 the newest delivered send time never moves": [("        self.newest_acked_sent_time = Some(sent);\n", "")],
  "D7 a send time's first snapshot kept, not its last": [("Some(last) if last.sent_time == now => *last = snapshot,", "Some(last) if last.sent_time == now => {}")],
  "D8 the ack time never moves": [("        self.acked_time = Some(now);\n", "")],
}
def run(label, src):
    open(f, "w").write(src)
    r = subprocess.run(["cargo", "test", "--locked", "--quiet", "--no-default-features", "--lib", "bw_estimation"], cwd=crate, capture_output=True, text=True)
    out = r.stdout + r.stderr
    names = [l.split()[1].split("::")[-1] for l in out.splitlines() if l.startswith("---- ")]
    print(f"{label}:\n    {'ok' if r.returncode == 0 else 'FAILED ' + ', '.join(names)}")
    for l in out.splitlines():
        if "estimate" in l and "B/s" in l:
            print("    ", l.strip())
try:
    run("patched", good)
    for label, src in ALT.items():
        run(label, src)
    for label, reps in M.items():
        s = good
        for a, b in reps:
            assert s.count(a) == 1, (label, a); s = s.replace(a, b)
        run(label, s)
finally:
    open(f, "w").write(good)
