state: done
started: 2026-12-26 02:00 UTC
heartbeat: 2026-12-26 02:05 UTC
by: WYn8wwmV
outputs: claude/server-quic-stack, 1a1f5c5be, PR 935

## Resume

2026-12-26 02:05 UTC: done: page 66ac4f6e3, line doc trimmed; gate stopped at prerequisites (no WASM pkg in this container), CI on PR 935; next: ledger done
2026-12-26 02:05 UTC: page corrected at 66ac4f6e3 on claude/server-quic-stack (PR 935); next: gate + line-doc size on merge with base, then done
2026-12-26 02:02 UTC: sources re-read (crates tarballs + quinn main 72f03d462 in scratch); next: edit docs/transport/server-quic-stack.md for B1, M1-M6, m1-m7, design.md line, transport line doc; push to claude/server-quic-stack (PR 935)
2026-12-26 02:00 UTC: claimed. Next: the brief.

## Result

Done 12-26, theory only, nothing built or run: `docs/transport/server-quic-stack.md` corrected in place on `claude/server-quic-stack` at 66ac4f6e3 (line doc 1a1f5c5be), draft PR 935; `docs/transport/design.md`'s §Open line moved.
B1: the spurious-loss undo is now the stack's gap (§1, §4 row, §5 column): quinn-proto 0.11.19 has none; quinn `main` at 72f03d462 has had it since 2025-10-07 (531ca90e, 92 lines, unreleased; Cubic restores, `cubic.rs:239–245`); noq 1.7.0 released. Cost cited: 8.22x/23.68x reordering, 1.01x/1.03x ordered, 4.2x for one event (measured, lab relay, no radio). Upstream's pacer still takes the window (`mod.rs:654–660`).
§6 does not move to D (theory): A–C reach D's three gains with up to three patches, one upstream's; A is no longer "nothing" where paths reorder. Decided by a reordering cell with the undo backported against without (the queued REORDERING-ON-QUINN row's ground).
M1–M6 closed: four patches for D (noq keeps 20/10 GSO); C about 70 lines plus a `delay` signature change; the trait's gap as lost/acked packet numbers, the pacer coupled to the window; `websocket.rs`'s `wtransport::Identity` and `server.rs` helpers; a resets column (RESET_STREAM_AT in none) and the tests that carry over; wtransport's pre-draft-06 ids, the shared web-transport server API (read at source). m1–m7 closed (quinn 0.11.11; six releases from 0.11.14 after 194 days; 0 of 40 far-jump; advisory shape labelled as the review's; noq 1.0 06-15, 31 vs 803 reverse deps; `main` read; `loss_bound.rs` 8x pacing hazard).
Gate: `scripts/gate.sh --quick --no-browser` stops at prerequisites in this container (no built WASM client); line-doc size checked on a scratch merge into `claude/release-v0` (12 286 bytes). CI did not run from here.
For the owner: the page said quinn's only weakness is its experimental BBR. That was wrong in one place: when packets arrive out of order, released quinn can slow down for a loss that never happened and never takes it back, even with plain Cubic. quinn's own development version and the fork noq fix that. Our lab saw such a mistake make a transfer several times slower, but only on a relay that shuffles packets, not when it delivers them in order. The advice stays: keep quinn, and copy quinn's own ~90-line fix if readers' links turn out to reorder.
