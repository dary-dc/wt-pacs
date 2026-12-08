# Spellings the fix does not hide, with made-up values: python3 probe.py <clone>/lab/host
import sys; sys.path.insert(0, sys.argv[1]); import runner
H = runner.hidden_values({"LAB_PUBLIC_ADDR": "1.0.0.10", "LAB_PRIVATE_ADDR": "10.0.0.5"}, {})
for t in ["host-001-000-000-010.pool", "static.10.0.0.1.provider", "2001-db8--5.v6"]:
    s = runner.scrub(t, H); print(repr(t), "->", s, "| second pass:", runner.leak(s, H))
