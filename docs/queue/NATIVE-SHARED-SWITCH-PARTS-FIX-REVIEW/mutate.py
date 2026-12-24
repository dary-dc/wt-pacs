"""Each mutant of client/native/src/redial.rs at the fix's tip, run against redial::tests; prints killed or SURVIVED."""
import subprocess, sys, pathlib
SRC = pathlib.Path(sys.argv[1]) / "client/native/src/redial.rs"
MUTANTS = [
    ("a dial while owed spends no try", "            self.tries += 1;\n        }\n        self.dialled_at", "        }\n        self.dialled_at"),
    ("the give-up one dial late", "if self.tries == TRIES {", "if self.tries == TRIES + 1 {"),
    ("the give-up one dial early", "if self.tries == TRIES {", "if self.tries + 1 == TRIES {"),
    ("a dial with nothing owed spends a try", "        if !self.owed.is_empty() {\n            if self.tries", "        if true {\n            if self.tries"),
    ("a frame does not restart the count", "                        self.tries = 0;\n                    }\n                    Event::Refused", "                    }\n                    Event::Refused"),
    ("the give-up does not restart the count", "                self.tries = 0;\n                self.fill = None;", "                self.fill = None;"),
    ("the give-up keeps the fill", "                self.tries = 0;\n                self.fill = None;", "                self.tries = 0;"),
    ("a session opening keeps the deadline", "                self.deadline = DIAL_DEADLINE;\n                self.session = Some", "                self.session = Some"),
    ("every failure doubles the deadline", "if err.downcast_ref::<tokio::time::error::Elapsed>().is_some() {", "if true {"),
    ("no failure doubles the deadline", "self.deadline = (2 * self.deadline).min(MAX_DIAL_DEADLINE);", ""),
    ("no 120 s cap", "(2 * self.deadline).min(MAX_DIAL_DEADLINE)", "2 * self.deadline"),
    ("the retry a second from the failure", "            Some(Outcome::DialFailed { conn: self.dials - 1, error: format!(\"{err:#}\") })\n", None),
    ("a failed bind sets no retry", "            self.retry_at = Some(self.dialled_at + REDIAL_EVERY);\n            return;", "            return;"),
    ("the dial uses the first deadline always", "self.endpoint.clone(), self.deadline)", "self.endpoint.clone(), DIAL_DEADLINE)"),
    ("dialled_at never set", "        self.dialled_at = Instant::now();\n        let conn", "        let conn"),
]
orig = SRC.read_text()
for name, old, new in MUTANTS:
    if new is None:
        old, new = "self.retry_at = Some(self.dialled_at + REDIAL_EVERY);\n                Some(Outcome::DialFailed", "self.retry_at = Some(Instant::now() + REDIAL_EVERY);\n                Some(Outcome::DialFailed"
    assert orig.count(old) == 1, name
    SRC.write_text(orig.replace(old, new))
    try:
        r = subprocess.run(["cargo", "test", "--quiet", "--lib", "redial::tests"], cwd=SRC.parents[1], capture_output=True, text=True, timeout=900)
        out = r.stdout + r.stderr
        verdict = "killed" if r.returncode else "SURVIVED"
        if "error[" in out: verdict = "killed (build)"
        fails = [l.split()[1] for l in out.splitlines() if l.startswith("test ") and l.endswith("FAILED")]
        print(f"{verdict}\t{name}\t{','.join(fails)}", flush=True)
    finally:
        SRC.write_text(orig)
