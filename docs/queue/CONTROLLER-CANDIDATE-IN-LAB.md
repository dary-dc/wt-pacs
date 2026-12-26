state: done
started: 2026-12-26 03:52 UTC
heartbeat: 2026-12-26 04:29 UTC
by: QSTD4FBj
outputs: claude/controller-candidate cf33ad156, draft PR 963 into claude/release-v0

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

Done 2026-12-26. The candidate the decision names (§5) is built under `lab-levers` as `--congestion cubic-classify-bound`: `cubic-restart`, skipping the cut on a loss that met no queue (RFC 9406's q*), unless the round lost over 2 % of what was in flight when it began (draft-ietf-ccwg-bbr-04 `IsInflightTooHigh`, quoted). No upstream or fork exists, so we wrote it. Cubic paces at its window, so there is no pacer. No default changes.
Carried: 114 code lines (`bounded_classify.rs`) plus 37 in `tuning.rs`, `main.rs` and `mod.rs`; no new dependency. quinn `main` (0.12.0, unreleased) costs about six lines here (`is_ecn`, `on_spurious_congestion_event`, metrics). The real cost of an upgrade is wtransport (0.7.2 is on 0.11) and our four patches.
Tests: ten, from the sources' equations (q* at 20 and 200 ms, then 20, 80 and 200 after the fix (corrected 2026-12-26 by CONTROLLER-STUDIES-GATHER), `>` at exactly 2 %, the round reset, β = 0.7); twelve mutants, all caught (one only after the test was strengthened).
Relay (measured: 20 Mbit/s, 50 ms, 50-packet tail drop, iid, 5 interleaved rounds): clean 19.40 against 19.40; 0.1 % 17.90 against 8.88 (×2.0); 1 % 3.08 against 2.71 (×1.14, no gain); 3 % 1.50 against 1.45. The plan's registered prediction (near the link rate at 1 %) is refuted; the round model, written after the run began, agrees in every cell's rate, after the fact (*corrected 12-26 by CONTROLLER-CANDIDATE-IN-LAB-FIX: this line first said "Every cell matched the derived round model"*); its 0.1 % queue prediction is refuted (p50 1.1 against clean 17.2).
Finding: at 1 % the 2 % bound trips on a single loss once fewer than 50 packets are in flight, so the decision's "✔ by design under the bound" holds at 0.1 % and not at 1 % on this link. A one-packet floor would give 7.7 at 1 % but 2.3 × Cubic at 3 % (derived, not built).
Outputs: `claude/controller-candidate` cf33ad156, draft PR 963 into `claude/release-v0`; `docs/transport/evidence/candidate-on-a-relay.md`; raw rows `lab/candidate-relay/rows/2026-12-26.tsv`.
Limits: one relay link, a debug server, no phone, no CoDel, no fall of the rate. The protocol was written 5 minutes after the run began. The gate stops at its WASM prerequisite (log on the ledger); the server tests pass with and without `lab-levers`. CI did not run.
For the owner: the candidate works as designed when one packet in a thousand is lost, at about twice today's speed. When one in a hundred is lost it gains nothing, because its 2 % safety limit trips on a single lost packet. Loosening the limit is your call, since it trades that case against pushiness on worse links.
