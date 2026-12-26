state: done
started: 2026-12-26 01:27 UTC
heartbeat: 2026-12-26 01:32 UTC
by: ceqzSYto
outputs: docs/queue/CARRIER-ASK-WAIT-REVIEW/findings.md; reviewed claude/ring-fewer-notices 433a54c8c, PR 940

## Plan

Decides: whether CARRIER-ASK-WAIT's result stands on PR 940 (`claude/ring-fewer-notices` 433a54c8c) or needs fix rows.
Checks, simplest first, each from the committed rows, not the pages' prose:
1. Pre-registration: 64dfd1e25 (page) and 5f37b515c (predictions) precede runs 51866275263 / 51869147039 (commit times vs run start).
2. Stamps sum to the asked frame's wait: recompute per ask from the raw stamp rows (stamps.py and by hand), count any ask whose hops do not sum.
3. Rerun's arms and order are the protocol's: five arms, five rounds, 1 GiB, seeded interleaved order as `ring-fewer-notices.md` writes it.
4. Numbers recomputed: medians, 46/100 vs 5/100 step counts, 24.2 vs 11.8 bound.
5. Claims inside fixtures (one emulator, one runner); no arm below its best; the provisional kept.
6. Code: the endpoint change (native-client, carrier, relay) read, its tests rerun and a mutant redone; nothing outside the brief; a simpler form looked for.
Ends "ready to merge: branch, commit" (not merged) or the fix rows.

## Resume

2026-12-26 01:30 UTC: 2026-12-26 01:30 UTC: checked pre-registration, order (seeded, as protocol), numbers recomputed from visits, sums, endpoint test+mutant; next: stamps code (stamps.rs/Stamps.kt/stamps_test.py), carrier overhead, findings, line doc, done
2026-12-26 01:27 UTC: claimed. Next: the brief.

## Result

Done: no blocker; ready to merge: claude/ring-fewer-notices, 433a54c8c (not merged, by the brief). Findings: `docs/queue/CARRIER-ASK-WAIT-REVIEW/findings.md`.
Fixtures: the committed rows of runs 51866275263, 51868796163, 51869147039 (one ubuntu-24.04 runner, android-36 x86_64 emulator, WebView 162); no time a phone's.
Rechecked from the rows: page pushed before each run (64dfd1e25 23:46:15 < 23:46:19; 5f37b515c 00:12:09 < 00:12:24); the rerun's 50 visits in the protocol's seeded order, five arms, five rounds, 1 GiB, 20 asks, no failure; stamps.py's output reproduced byte for byte; every carrier ask (600) has each hop 1–6 once inside its window, sums equal to the wait; the table's medians, bounds (11.8, 23.7) and over-25 ms counts recomputed.
Code: the buffer test and its mutant redone (caught), the stamps' Rust and Python tests mutated (caught); native-client 18, carrier 15, stamps_test 3 pass; comment budget, line-doc size ok.
Minors m1–m7: in the ring arms 5→6 also holds ring.take and the partial tells, so "hand-overs under 1 ms" is shown for port only (port alone shows the steps, verdict stands); hop 6's table wording; "expected refuted, before the counted run" pushed after it started; the sum check is by construction; the relay's steps are derived from ws's wait; the product's buffer change has no measured effect yet (ASKED-FRAME-STEPS to decide keep or revert); the last two pushes ran no CI.
Not run: the full gate (no wasm-pack here, not installed; gate.log on the ledger); CI's gate did not run (PR 940's base is not claude/release-v0). The line doc is the producer's branch's, not changed by this review.
In plain words: the measurement was done as registered and its numbers come out the same when recomputed from the raw data. Its conclusion — the app's plumbing is not what delays a lone frame; the network code receiving it is — holds, with one gap: in the two shared-memory arms a small wait for room in the memory is counted in with the network's time, which the next row can split out.
