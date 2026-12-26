state: done
started: 2026-12-26 04:02 UTC
heartbeat: 2026-12-26 04:14 UTC
by: HDWmbY84
outputs: claude/controller-release-default, 9a6a006bc, PR 959

## Resume

2026-12-26 04:13 UTC: B2 fixed 6a4218715: test on default, relay paced, 10/10, mutant 3/3 red, cargo test green; next: gate --brief to ledger, line-doc size on merged tree, PR 959 body (B1, m1), result
2026-12-26 04:10 UTC: B2 rows pushed on the ledger (docs/queue/CONTROLLER-RELEASE-DEFAULT-FIX/rows.tsv): fails only on the unpaced relay, drops not the cause (4 MiB all: no drops, still fails), paced relay passes all arms; next: test on the default with the relay paced, mutant, evidence doc, PR body
2026-12-26 04:03 UTC: B1 docs pushed 0e1fb4761; PR body still owed; next B2: instrument the ranked test (per-socket drops from /proc/net/udp, server cwnd/lost via stats) under cubic-restart, cubic, bbr
2026-12-26 04:02 UTC: claimed; on claude/controller-release-default acfda0d47; next B1 docs (defaults.md, transport/design.md), then B2 the ranked test under cubic-restart
2026-12-26 04:02 UTC: claimed. Next: the brief.

## Result

B1, B2, m1, m2 closed on `claude/controller-release-default` `9a6a006bc` (PR 959 updated, draft, not merged).
B1: PR 959's "what gets worse", `docs/defaults.md` and `docs/transport/design.md` §Decided carry DEEP18's ~2.6–3.7× jump and ~1.5–1.7× fill (derived), `bbr` ahead in 8 of 12 random-loss readings and ×1.06–1.08 (measured, relay); "on every measured cell" corrected in place; the decision cited at `f3b0c56d9` / `4795028d3`.
B2 (measured, behaviour; one 4-vCPU container, loopback, the test's own fixture; 3 controllers × 4 relay forms × 3 rounds, seeded interleave; rows `docs/queue/CONTROLLER-RELEASE-DEFAULT-FIX/rows.tsv`): the cause is the test's unpaced relay. After the silence `cubic-restart` restarts slow start with no threshold; on loopback its window reaches 1.66–1.79 MB within milliseconds, so fill bytes sent behind the ask in rank order land with the ask's end. Drops are not the cause: every socket at 4 MiB, no drops, still red (32–33 of 48); relay paced at one datagram per 20 µs (queue unbounded or 100), all three controllers pass at 1 of 48.
The test now runs on the default with only that removed (the relay paced): 10 of 10; mutant (rank never set) red 3 of 3, 48 of 48; `cargo test -p series-server` green. No product defect found, so no fix row. Slow start's overshoot after a silence on a real queue is unmeasured: CONTROLLER-TESTS' bytes-sent question.
m1: the PR names all three mutant-failing tests. m2: the test's comment is a one-line pointer. Evidence: `docs/transport/evidence/ask-behind-fill-headers.md` §The test under `cubic-restart`.
Gate here stops at the WASM prerequisite (`client/transport/wasm/pkg` missing, no tool installed); comment budget and line-doc size pass on the merged tree (transport.md 12 286 of 12 288 bytes). CI did not run from here.
For the owner, plainly: the review was right that the old explanation ("the relay's buffer") was unproven. The real reason the test failed is that the test's fake network had no speed limit, so after the pause the new default sent a big burst that arrived all at once, and the test could not tell "sent after the ask" from "arrived with it". With a speed limit, as every real network has, the default sends the ask first, as it should. The PR now also lists, in what gets worse, that behind a very deep queue a jump can be about 3× slower than with `bbr`. The merge is yours.
