state: done
started: 2026-12-26 06:16 UTC
heartbeat: 2026-12-26 06:24 UTC
by: zLB5YkWp
outputs: claude/work-ledger, bb3a66589 (findings, fix rows), PR 965 reviewed at 9ffb88d6b: not ready (B1)

## Plan
Blind review of PR 965 (`claude/sitting-c-tools` at `9ffb88d6b`, into `claude/release-v0`); by none of its writers (rzU7WoHm, G3893L45).
Decided: §Reviews for code. In order: (1) `lab/phone/link_facts.py`'s definitions against `PHONE-SITTING-C.md` word for word
(q* 4-16 ms, fact 1's two counts and round, the falls, the buffer, the quiet sample and the wake, the percentiles, the voids);
`losses.py`'s q* as the page's. (2) `cc_trace.rs`'s new fields against the wrapper's sources (quinn-proto 0.11.19's `on_sent`,
`on_ack`), and the `unix_ms` addition. (3) The mutants redone on a sample from `mutants.md` plus my own; tests rerun
(cargo test -p server-telemetry, lab/phone tests). (4) B14's ids against run 51902358764's artifact; CI gate run 51902363518 read
(the product EADDRINUSE and lab). (5) Nothing outside the brief changed; the simpler form looked for. Findings to
`docs/queue/SITTING-C-TOOLS-REVIEW/findings.md`; ends "ready to merge: branch, commit" or fix rows appended. Not merged.

## Resume

2026-12-26 06:21 UTC: read link_facts.py against the page, cc_trace.rs against quinn-proto 0.11.19 (target/.../out source): one on_sent a poll_transmit, buffer cleared a call: the same-now growth rule undercounts (B1 candidate); tests pass, mutants redone (4 Python boundary survivors); next: B14 ids from run 51902358764, CI run 51902363518, then findings.md
2026-12-26 06:16 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26, B1 found. A blind review of draft PR 965 (`claude/sitting-c-tools` `9ffb88d6b`) against `PHONE-SITTING-C.md` at `0d4f8a311`. Findings are in `docs/queue/SITTING-C-TOOLS-REVIEW/findings.md`. **Not ready to merge.** Nothing was run on a phone or the lab host.
The reader `link_facts.py` matches the page's definitions word for word: q*, the upper bound and estimate, the round, the join, the falls, the buffer, the quiet sample, the wake, the outcomes and the voids. One void sentence on the page is worded wrong and the reader is right (m2).
`rtt_latest_us`, the resync and the loss subtraction are correct against quinn-proto 0.11.19 (source read).
B1: quinn calls `on_sent` once per send call, with the whole call's buffer (`connection/mod.rs` 934–937). The wrapper treats a length that grew at one `now` as the same call's, so `in_flight_at_send` counts low by up to an earlier call of the drive (up to about 29 kB, derived). That pushes fact 3 toward samples counted quiet when they were not. The cc test pins the wrong model (3 600 against quinn's 4 800). The fix is the simpler code: add each call's bytes whole.
Mutants redone: four Rust and six Python fail. Four boundary mutants survive (m1).
B14's ids were verified from run 51902358764's artifacts: checksums, the config blob hashes and the architectures. B14 must be rebuilt after the fix.
CI run 51902363518: product is red on an existing port race (`server.rs:617`; it passes on the PR tree here; m3). The lab job hung in tool install for over an hour.
Appended: SITTING-C-TOOLS-FIX and SITTING-C-TOOLS-FIX-REVIEW. No line doc was edited, because the only output branch is the author's.
For the owner: the new records and the script are right except one count, the data already on its way when a packet left. That count misses short bursts, which makes busy moments look quiet. The fix deletes a subtraction and rebuilds the sitting's server image.
