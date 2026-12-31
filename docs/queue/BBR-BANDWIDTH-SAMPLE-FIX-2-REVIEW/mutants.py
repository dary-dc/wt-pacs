import subprocess, sys, pathlib
crate = pathlib.Path(sys.argv[1]); f = crate / "src/congestion/bbr/bw_estimation.rs"
orig = f.read_text()
M = [
 ("R1 the record before the acknowledged packet's, not its own", "let Some(p) = self.sent.get(i).copied().filter(|s| s.sent_time == sent) else {", "let Some(p) = self.sent.get(i.saturating_sub(1)).copied() else {"),
 ("R2 records never drained", "        self.sent.drain(..i);\n", ""),
 ("R3 send interval from the packet's own record time (always 0)", "let send_elapsed = sent - p.newest_acked_sent_time;", "let send_elapsed = sent - p.sent_time;"),
 ("R4 delivered is this packet's bytes only", "self.total_acked - p.total_acked,", "bytes,"),
 ("R5 the sum of the two intervals, not the longer", "send_elapsed.max(ack_elapsed),", "send_elapsed + ack_elapsed,"),
 ("R6 ties with the newest delivered send time rejected", "is_some_and(|newest| sent < newest)", "is_some_and(|newest| sent <= newest)"),
 ("R7 the newest delivered send time set before the sample (send interval from itself)", "        self.newest_acked_sent_time = Some(sent);\n        let send_elapsed = sent - p.newest_acked_sent_time;", "        self.newest_acked_sent_time = Some(sent);\n        let send_elapsed = sent - self.newest_acked_sent_time.unwrap();"),
 ("R8 the application-limited flag ignored", "if !app_limited && self.max_filter.get() < bandwidth", "if self.max_filter.get() < bandwidth"),
 ("R9 the ack interval doubled (an underestimate by half)", "send_elapsed.max(ack_elapsed),", "send_elapsed.max(ack_elapsed * 2),"),
 ("R10 the ack interval 0.8x (an overestimate by a quarter)", "send_elapsed.max(ack_elapsed),", "send_elapsed.max(ack_elapsed * 4 / 5),"),
 ("R11 the send interval 0.8x", "send_elapsed.max(ack_elapsed),", "(send_elapsed * 4 / 5).max(ack_elapsed),"),
]
def run():
    r = subprocess.run(["cargo","test","--locked","--quiet","--no-default-features","--lib","bw_estimation"], cwd=crate, capture_output=True, text=True)
    if r.returncode == 0: return "    ok (survives)"
    fails = [l.split("::")[-1].split()[0] for l in r.stdout.splitlines() if l.startswith("---- ")]
    msgs = [l.strip() for l in (r.stdout+r.stderr).splitlines() if "estimate" in l and "B/s" in l]
    return "    FAILED " + ", ".join(fails) + ("\n     " + "\n     ".join(msgs[:3]) if msgs else "") + ("" if fails else "\n     (build) " + r.stderr[-300:])
try:
    print("patched:"); print(run())
    for name, a, b in M:
        assert orig.count(a) == 1, name
        f.write_text(orig.replace(a, b)); print(name + ":"); print(run(), flush=True)
finally:
    f.write_text(orig)
