Both files: runs.py, seed 20261226, one cloud container (4 CPUs, debug build, loopback), suites of one arm at once, the
arms per round in the seeded order, 18 rounds. before = b0aea33ac, after = bf295642b (the reconnect test given
`native_client::redial::SILENCE`, 3 s); both binaries patched by SWITCH-CLIENT-LOADED-SILENCE's gap.py (GAP) and this
row's gap.py (RGAP, RQUIET). gaps-runs.tsv: two suites at once, 2026-12-24 10:41-10:53 UTC, binaries without RQUIET.
triple-runs.tsv: three suites at once, 10:55-11:13 UTC, binaries rebuilt with RQUIET (the test code otherwise the same).
The gaps are between the reader's media rows (a frame's first byte, half, last byte), not every read: a row gap bounds
the read gap from above. udp_rcvbuf_drops is host-wide, all suites of the round together.
