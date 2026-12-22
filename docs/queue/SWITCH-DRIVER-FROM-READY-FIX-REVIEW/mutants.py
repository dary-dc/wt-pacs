"""Each mutant: one exact replacement in switches.py; the suite must fail. Run from lab/session-survival."""
import shutil, subprocess, sys
M = [
 ("list ignored", "offsets = a.offsets or round_offsets_ms(", "offsets = round_offsets_ms("),
 ("count check gone", "    if len(offsets) != len(plan):\n        raise SystemExit", "    if False:\n        raise SystemExit"),
 ("more offsets than rounds accepted", "if len(offsets) != len(plan):", "if len(offsets) < len(plan):"),
 ("seed with offsets allowed", "if a.seed is not None and a.offsets:", "if False:"),
 ("negative allowed", "if any(ms < 0 for ms in offsets):", "if False:"),
 ("round 0's offset everywhere", "offsets[r]", "offsets[0]"),
 ("rows carry 0", '"offset_ms": offsets[r]}', '"offset_ms": 0}'),
 ("one_round gets 0", "one_round(device, a, url, nonce, offsets[r])", "one_round(device, a, url, nonce, 0)"),
 ("offsets reversed", "offsets[r]", "offsets[-1 - r]"),
 ("m2 gone", "if not a.simulate and a.mobile_data_always_on is None:", "if False:"),
 ("m2 inverted to simulate", "if not a.simulate and a.mobile_data_always_on is None:", "if a.simulate and a.mobile_data_always_on is None:"),
 ("offset ignored in timing", "from_ready_s = at_s + offset_ms / 1000", "from_ready_s = at_s"),
 ("m1 clamp restored (equivalent)", "return seen - (row[\"ready_seen_at\"] - row[\"ready_at\"]) / 1000", "return seen - max(0, row[\"ready_seen_at\"] - row[\"ready_at\"]) / 1000"),
]
src = open("switches.py").read()
shutil.copy("switches.py", "/tmp/switches.py.orig")
try:
    for name, old, new in M:
        if old not in src:
            print(f"MISSING {name}"); continue
        open("switches.py", "w").write(src.replace(old, new))
        r = subprocess.run([sys.executable, "-B", "-m", "unittest", "switches_test"], capture_output=True, text=True)
        print(("killed  " if r.returncode else "SURVIVED"), name)
finally:
    open("switches.py", "w").write(src)
