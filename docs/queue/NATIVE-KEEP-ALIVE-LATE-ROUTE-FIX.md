state: done
started: 2026-12-25 00:17 UTC
heartbeat: 2026-12-25 00:22 UTC
by: thAzjgYS
outputs: claude/native-keep-alive-late-route, 2448c66c7, PR 845

## Resume

2026-12-25 00:21 UTC: 2448c66c7: (1)-(4), m1, m2, line doc pushed. Next: merged-tree size check onto claude/native-keep-alive-arm, gate, done.
2026-12-25 00:19 UTC: a7bed2fd4: plan (1) and (2) done (resume_from_lost_ms from netlink del_addr, test+4 mutants, both runs.tsv; m2 taken). Next: (3) client-keep-alive-netem.md in place with was; (4) 14 of 20 holds on one origin, unchanged; m1; line doc; size check on merged tree; done.
2026-12-25 00:17 UTC: claimed. Next: the brief.

## Result

Done 12-25: B1 closed on `claude/native-keep-alive-late-route` at 2448c66c7 (PR 845, into `claude/native-keep-alive-arm`), not merged; NATIVE-KEEP-ALIVE-LATE-ROUTE-FIX-REVIEW is next.
(1) `keep_alive_rows.py`: `resume_from_lost_ms`, the resume from the client's first netlink `del_addr` (Wi-Fi lost) for every arm. Not "the first netlink row": 12-24's run 2-C0 has a `new_link` in its warm-up (16.4 ms, before frame 0 is whole). Test extended (one origin; a killed run), and each of 4 mutants fails it. m2 taken (a `-9` exit code).
(2) Both cells' `runs.tsv` regenerated, their first six columns byte-identical.
(3) `client-keep-alive-netem.md`, in place with each *was*: resumes from Wi-Fi lost are C0 243–279, C0-ka 241–277, E-err 243–278 ms (*measured*, recomputed by hand for 00-E-err, 00-C0 and 00-C0-ka). E-err is below C0-ka in 8 of 20 and below C0 in 13 of 20, a tie (*was* "below C0-ka's in all 20"). The capture now reads "reached the router" at 109–134 / 110–131 / 109–137 ms (re-read here from the pcaps). It left the client about 69–94 ms after Wi-Fi lost (*derived*, less `cell`'s 40 ms). The lengths are IP lengths: 69–72, 69–71 and 58 bytes.
(4) `client-keep-alive.md`'s "14 of 20" is unchanged: still 14 of 20 on one origin.
m1: *NM* §5.3 now says C0 lived 16 of 20 in the first cell. The verdict line is unchanged. The line doc is 12 287 B on the merged tree.
Fixtures and limits: one GitHub runner, netem emulation (12-25) and emulate.sh (12-24). No phone, no radio. Times are compared only between arms run on the same machine.
For the owner: the page said migration (E-err) got the transfer going again about 70 ms sooner than the other arms. It did not. Each arm's clock started at a different event. On one clock, from the moment the client loses Wi-Fi, all three resume within the same 241–279 ms. So this cell gives no reason to prefer migration. Nothing is chosen from it, as before.
Gate: `scripts/gate.sh --quick` stopped at its prerequisites because this container has no built WASM client (`gate.log`). CI's gate does not run on this branch. On the merged tree I ran by hand the steps this change touches: `keep_alive_rows_test.py`, `emulated_rows_test.py`, the comment budget and the line-doc size. All pass.
