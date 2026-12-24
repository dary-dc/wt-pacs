rerun.tsv: SWITCH-CLIENT-RECONNECT-SILENCE's runs.py with the seed changed to 20261224 (the copy here), three suites of
one arm at once, 18 rounds, one cloud container (4 CPUs, 15 GB, debug build, loopback), from 2026-12-24 11:58 UTC.
before = b0aea33ac, after = 9926a3b53 (PR 788's tip; its lab code is bf295642b's), both patched by that row's gap.py
(RGAP, RQUIET); the silence test's GAP is not patched in, so silence_gap_us is empty. The gaps are between media rows:
an upper bound on the read gap. udp_rcvbuf_drops is host-wide.
