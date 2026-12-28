state: done
started: 2026-12-28 00:39 UTC
heartbeat: 2026-12-28 00:50 UTC
by: KLJF3LRF
outputs: claude/work-ledger cf1cac334 (findings, FIX-2 rows); reviewed claude/page-redials-on-a-full-memory dfb9f72c3, PR 1082, not merged

## Resume

2026-12-28 00:41 UTC: claimed; read diff 36319b366..dfb9f72c3; candidate finding: a full arriving after an unwanted frame's give-back leaves the hold on with nothing held (landing no longer ends it). Next: worktree /tmp/rv at dfb9f72c3, carrier tests on 36319b366 vs fix, contract clauses on 36319b366, mutants, recount run-52192429911 rows
2026-12-28 00:39 UTC: claimed. Next: the brief.

## Result

Not ready to merge: PR 1082, `claude/page-redials-on-a-full-memory` at `dfb9f72c3`; one blocker, fix rows appended (`docs/queue/PAGE-REDIALS-ON-A-FULL-MEMORY-FIX-REVIEW/findings.md`).
* Held: B1 (carrier) closed: `cargo test` 20/20; the new test fails with the `36319b366` rule and with the told-whole wake removed. M1, M2 closed: contract shared 78/78, journal 82/82; the landing clause fails with the page at `36319b366`, the own-envelope clause with the fake's old rule, the give-back clauses with `placeGivenBack` inert, the unwanted clause with `portLink`'s unwanted give-back bypassing the sink.
* Rerun 52192429911 recounted from its rows (*measured*, API 36 emulator, WebView 162, `dbts_a1`, one run, behaviour only): fill 1.024/1.028, slow 1000 1.035/1.025, slow 5000 1.025/1.044, one dial each; mutant 12 dials, 2.826; written 67 812 891 everywhere. Matches the page.
* B1 (new, *derived*; the page's half shown by a clause variant, quiet 0 ms on both links): the carrier's `full` can arrive after the page has given back the frame it named (an unwanted frame is given back inside its `at` handler); the hold is then set with nothing held, and since landings no longer end it, a path dying in the next envelope goes unseen until QUIC's idle timeout. Fix: the hold only while the page holds a place.
* Appended: PAGE-REDIALS-ON-A-FULL-MEMORY-FIX-2 and its review. Gate not run whole here (no WASM client); type-check and comment budget ok.
In plain words: the fix works and the slow page now connects once, but one narrow case is left where the page can still be told "wait" after it has already let go of the frame, and would then miss a dead connection for a long time; a small follow-up fixes that.
