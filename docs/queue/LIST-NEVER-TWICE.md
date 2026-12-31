state: done
started: 2026-12-31 18:14 UTC
heartbeat: 2026-12-31 18:34 UTC
by: FEHLwTQ4
outputs: ledger docs/queue/LIST-NEVER-TWICE/ at 19b3fa6145; nothing built; no PR

## Resume

2026-12-31 18:33 UTC: page.md pushed; next: line doc note, then done
2026-12-31 18:32 UTC: checker done and pushed (results.txt, results-wider.txt); model grid rerun identical; next: page.md
2026-12-31 18:25 UTC: checker pushed (check/orders.py, results.txt); wider run of build, 7, R, 6 running; next: model rows for AWAY-BACK, R's cost derived, page.md
2026-12-31 18:17 UTC: claimed; reading LIST-SIMPLEST-SERVER and its model; next: the ways table, an exhaustive checker in docs/queue/LIST-NEVER-TWICE/check/
2026-12-31 18:14 UTC: claimed. Next: the brief.

## Result

Page `docs/queue/LIST-NEVER-TWICE/page.md` on the ledger; nothing built, no branch.
Answer: no design keeps both promises with lists alone (LIST-SIMPLEST-SERVER §2.3 extended to the page: naming a frame until it lands sends frames never written; naming it once begun leaves a gap, twice).
Checked over every order of events (`check/orders.py`, 3 frames, 3 views, losses, new connections, acks; wider run for survivors): only `forget` (7′), a count (6) and a new connection (R) hold; 3a, 3b, ack-cleared and the page-side variants fail; the build's `request_frame` can write a frame the newest list left out. Seven faults put back, each caught.
Model (LIST-TWO-GAINS, LIST-SIMPLEST-SERVER's arms) rerun byte-identical: `forget` sends nothing twice in AWAY-BACK, waits identical to 3a.
Correction: way 6 needs the count resent at landing, or a lost frame never comes.
Root removal: holding coded bytes until decoded removes the decoder cases; a device without a store still needs landed frames again.
Owner's decision: A (recommended) `forget`, one field, a bit per frame for the connection; or B no field, a new connection when a frame landed here is needed again, ≈ 0.16 s (r40) to 0.87 s (r150) each time (derived), on every return past the memory window without a store.
