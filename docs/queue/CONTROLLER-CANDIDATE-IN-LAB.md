state: started
started: 2026-12-26 03:52 UTC
heartbeat: 2026-12-26 04:27 UTC
by: QSTD4FBj
outputs: claude/controller-candidate e0be09c23

## Plan
Decided by CONTROLLER-DECISION §5 (page.md): `cubic-restart` + skip the cut on a loss that met no queue (RFC 9406's q*), unless the round's loss exceeds 2 %. No upstream or fork implements it (none cited by the page), so it is written by us; Cubic paces at its window in quinn, so no pacer.
Options, simplest first: (a) the bound in front of the classifier as one server module under `lab-levers`, `--congestion cubic-classify-bound`; (b) the bound added to `lab/cc-classify` and `lab-levers` pulling that crate (a product feature on a lab crate: ruled out by the product-lab boundary); (c) BBRv3's per-packet form (RS.lost vs P.tx_in_flight, a record per packet in flight): more state for the same bound, kept as the source of the equation only.
Bound, from draft-ietf-ccwg-bbr-04 §5.5.10.2 `RS.lost > RS.tx_in_flight * BBR.LossThresh`, with P = the round's first packet: lost since the round began > 2 % of the bytes in flight when it began.
Tests: q* (RFC 9406), the bound's `>` at exactly 2 %, the round reset, Cubic's β = 0.7 cut over the bound (RFC 9438), CE and persistent always cut; each mutated.
Relay check: `lab/scripts/link_impair.py` (no root), a fill at 1 % and 3 % iid and clean, both arms interleaved; predicts (theory) the candidate near the link rate at 1 % and Mathis's rate at 3 %, `cubic-restart` at Mathis's in both.
Count the lines carried; quinn upgrade cost read from the trait's diff 0.11 → main. No default changes. Checked by `cargo test`, mutation log, gate.

## Resume

2026-12-26 04:27 UTC: 04:31 UTC: results pushed e0be09c23 (candidate holds at 0/0.1/3 %, no gain at 1 %). Next: line doc, gate, draft PR into claude/release-v0, done
2026-12-26 04:16 UTC: 04:17 UTC: relay rows rounds 1-2 pushed (426d68980); run continues to ~04:30. Next: results in candidate-on-a-relay.md §5, design.md line, line doc, gate, draft PR into claude/release-v0
2026-12-26 04:07 UTC: 04:07 UTC: claude/controller-candidate c79b022a2: evidence file with protocol. Relay run in progress (5 rounds, ~25 min from 04:05) into lab/candidate-relay/rows/2026-12-26.tsv (local, not yet committed). Next: results, design.md line, line doc, gate, draft PR into claude/release-v0
2026-12-26 04:05 UTC: 04:05 UTC: claude/controller-candidate 8c27709a7 (controller, tests, run.sh, round_model.py). Relay run started 04:05 (5 rounds, seed 1, ~25 min) to lab/candidate-relay/rows/2026-12-26.tsv. Next: evidence docs/transport/evidence/candidate-on-a-relay.md with the protocol, then results, controllers.md, line doc, draft PR into claude/release-v0
2026-12-26 03:57 UTC: 04:15 UTC: claude/controller-candidate 8cce97b97: bounded_classify.rs + 12 mutations (log in scratch, to land in the evidence). Next: relay check with lab/scripts/link_impair.py, then evidence + docs + draft PR
2026-12-26 03:52 UTC: claimed. Next: the brief.

## Result
