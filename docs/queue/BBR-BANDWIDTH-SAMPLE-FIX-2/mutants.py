"""Run the two bw_estimation tests on the patched file and on each mutant; restore the file after."""
import subprocess, sys
crate = sys.argv[1]
f = f"{crate}/src/congestion/bbr/bw_estimation.rs"
good = open(f).read()
GUARD = """        if self.acked_time != Some(now) {
            self.prev_total_acked = self.total_acked;
            self.prev_acked_time = self.acked_time;
            self.acked_time = Some(now);
            self.prev_acked_sent_time = self.acked_sent_time.take();
        }
        self.acked_sent_time = self.acked_sent_time.max(Some(sent));
        self.total_acked += bytes;"""
PUBLISHED = """        self.prev_total_acked = self.total_acked;
        self.total_acked += bytes;
        self.prev_acked_time = self.acked_time;
        self.acked_time = Some(now);"""
M = {
  "published per-packet update (the guard and the send interval both removed)": [(GUARD, PUBLISHED), ("(now - prev_acked_time).max(send_elapsed)", "now - prev_acked_time")],
  "per-frame only (BBR-BANDWIDTH-SAMPLE-FIX as pushed: no send interval)": [("(now - prev_acked_time).max(send_elapsed)", "now - prev_acked_time")],
  "M3 prev_total_acked never moves": [("            self.prev_total_acked = self.total_acked;\n", "")],
  "M4 the guard inverted (==)": [("self.acked_time != Some(now)", "self.acked_time == Some(now)")],
  "M6 acked_time stuck at the first frame": [("            self.acked_time = Some(now);\n            self.prev", "            self.acked_time = self.acked_time.or(Some(now));\n            self.prev")],
  "M7 min of the two intervals, not max": [(".max(send_elapsed)", ".min(send_elapsed)")],
  "M8 the previous frame's send time never kept (send interval always 0)": [("self.prev_acked_sent_time = self.acked_sent_time.take();", "self.acked_sent_time = None;")],
  "M9 send interval from the frame's first packet, not its newest": [("self.acked_sent_time.max(Some(sent))", "self.acked_sent_time.or(Some(sent))")],
  "M10 send interval measured from the frame before the previous": [("self.prev_acked_sent_time = self.acked_sent_time.take();", "self.prev_acked_sent_time = self.prev_acked_sent_time.or(self.acked_sent_time.take());")],
}
def run(label, src):
    open(f, "w").write(src)
    r = subprocess.run(["cargo", "test", "--locked", "--quiet", "--no-default-features", "--lib", "bw_estimation"], cwd=crate, capture_output=True, text=True)
    out = r.stdout + r.stderr
    fails = [l.strip() for l in out.splitlines() if "estimate" in l and "B/s" in l]
    names = [l.split()[1] for l in out.splitlines() if l.startswith("---- ")]
    print(f"{label}:\n    {'ok' if r.returncode == 0 else 'FAILED ' + ', '.join(n.split('::')[-1] for n in names)}")
    for l in fails: print("    ", l)
try:
    run("patched", good)
    for label, reps in M.items():
        s = good
        for a, b in reps:
            assert s.count(a) == 1, (label, a); s = s.replace(a, b)
        run(label, s)
finally:
    open(f, "w").write(good)
