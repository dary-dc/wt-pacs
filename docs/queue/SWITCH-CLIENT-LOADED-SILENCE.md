state: started
started: 2026-12-24 09:18 UTC
heartbeat: 2026-12-24 09:26 UTC
by: 5yfofWhJ
outputs: (none yet)

## Resume

2026-12-24 09:26 UTC: 10:05 UTC: cpu-runs.tsv (ledger e870f1991): the test alone beside 4 busy loops passes 10/10 both arms, ~55-65k host UDP receive drops a run before vs 670-1020 after. Running 18 suite rounds alone+paired: cd docs/queue/SWITCH-CLIENT-LOADED-SILENCE; python3 -I runs.py <scratch with before.bin=49d5e43e4+log.patch, after.bin=6eabff2de+log.patch> suite suite-runs.tsv. Next: commit tsv, mutate the test, §7, line doc, PR 788.
2026-12-24 09:24 UTC: 09:50 UTC: cause located in rows (diag assert): the second silence comes 1.2-2 s after conn=1's handshake, mid-transfer with frames in flight, not while dialling; 2 of 6 paired suites fail at 49d5e43e4 (before the slow-link relay's reader thread), 0 of 8 at 6eabff2de. Next: RcvbufErrors per run of the test alone under CPU load, before/after interleaved; then 18 rounds alone+paired; §7; line doc.
2026-12-24 09:18 UTC: claimed. Next: the brief.

## Result
