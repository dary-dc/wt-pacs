state: started
started: 2026-12-21 14:34 UTC
heartbeat: 2026-12-21 14:39 UTC
by: vQkAoKVA
outputs: (none yet)

## Plan

Decided by the brief: a blind review of `docs/native/evidence/native-migration.md` (PR 582, `claude/native-migration-theory`
4b5994f84); findings here, nothing merged, no code. Steps, each pushed: (1) read the brief, the file and its read-first
inputs (network-change.md §3-§6 on `claude/network-change-theory`, quic.md, quic-compared.md §4.5/§8.5, WIRE.md);
(2) re-fetch every quoted page and compare verbatim; (3) re-read each quinn/quinn-proto claim at the version Cargo.lock pins;
(4) redo every derivation and band of (d) from the terms; (5) check the protocol (e) against CLAUDE.md §Measurement:
interleaving, where the host saturates, intervention checks first, decision rule fixed, refutations; (6) findings ranked
B (blocker) / M / m / n in `findings.md`; blockers append -FIX and -FIX-REVIEW rows by the review fix loop.
Checked by: each finding names its line, the source or derivation, and the fix.

## Resume

2026-12-21 14:39 UTC: sources re-read: crates (checksums match), RFC 9000, Android pages and AOSP files, Apple JSON; derivations redone. Found: anti-amplification lower bound (E >= 2R for >1 datagram), dual-stack v4-mapped resets, decision rule, blocks not interleaved, arms' starting binding. Next: write findings.md, append FIX rows
2026-12-21 14:34 UTC: claimed, plan pushed; file read (PR 582 at 4b5994f84). Next: sources (crates, pages), derivations, protocol; findings to docs/queue/NATIVE-MIGRATION-THEORY-REVIEW/findings.md
2026-12-21 14:34 UTC: claimed. Next: the brief.

## Result
