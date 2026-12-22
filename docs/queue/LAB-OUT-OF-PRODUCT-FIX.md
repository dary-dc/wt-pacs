state: done
started: 2026-12-22 21:38 UTC
heartbeat: 2026-12-22 22:08 UTC
by: LaqJTadu
outputs: claude/lab-out-of-product, fa51d36bc, PR 637

## Resume

2026-12-22 21:43 UTC: m1 cc8173018, m3 b69ccf6d3, m4 5cb84aa13, m5 e5088d728 pushed; cargo test 159/177. Next: gate --brief --log /tmp/wt-ledger/docs/queue/LAB-OUT-OF-PRODUCT-FIX/gate.log, line doc, PR 637 body.
2026-12-22 21:41 UTC: m1 cc8173018, m3 b69ccf6d3, m4 5cb84aa13 pushed; ISOLATION-NEED told (ledger a1b5da26b). Next: m5 Fill::new in server planner.rs, cargo test both builds, gate --brief, line doc, PR 637 body.
2026-12-22 21:40 UTC: m1 done cc8173018 (sources.js, test, gate step deleted; docs point at b1c7a996f). Next: note on ISOLATION-NEED status, then m3 client/paint/README.md, m4 docs/paths-inventory.md C8, m5 Fill::new, each a commit on claude/lab-out-of-product.
2026-12-22 21:38 UTC: claimed. Next: the brief.

## Result

Done. m1 to m5 of LAB-OUT-OF-PRODUCT-REVIEW fixed on `claude/lab-out-of-product` fa51d36bc, PR 637 updated (draft, into `claude/release-v0`, not merged); one commit each.
m1 cc8173018: `git grep` again found no caller of `lab/frame-clock/sources.js` but its own test; it (37 lines), its test (112) and its gate step are deleted; clock.js, ARCHITECTURE, client/design and the frame-clock evidence page point at b1c7a996f; ISOLATION-NEED's status file told its `wait` reason is gone. m2 falls with m1.
m3 b69ccf6d3: the paint README says the one-poll mutant survives most runs (review's 2 of 3), so the check cannot be relied on to catch it.
m4 5cb84aa13: paths inventory C8 corrected in place. m5 e5088d728: `Fill::new` one literal with the lab field cfg'd.
Checked (measured, a cloud container, Node 22, SwiftShader): cargo test --lib 159 default and 177 lab-levers; check_lab_absent and comment budget pass; 42 of the gate's 48 node steps pass, four need the TS builds, crafted.mjs (?client=ws) and perf_counts.mjs fail the same at b1c7a996f. Not run: scripts/gate.sh (no wasm-pack; gate.log and checks.md in docs/queue/LAB-OUT-OF-PRODUCT-FIX/). No product behaviour changes.
For the owner, in plain words: three playback-clock variants kept for an experiment no one has run since November are gone, with their test; the docs that named them now say where to find them in history. Two notes and one line of server code were tidied as the reviewer asked. Next is the fix review, LAB-OUT-OF-PRODUCT-FIX-REVIEW.
