state: done
started: 2026-12-26 12:51 UTC
heartbeat: 2026-12-26 13:08 UTC
by: YhvCh6iy
outputs: docs/queue/FALLBACK-SWITCH-WITHOUT-TYPE-FIX-REVIEW/findings.md on claude/work-ledger e7f1fddb4; ready to merge claude/fallback-switch-without-type f8dee678c (PR 924)

## Resume

2026-12-26 12:58 UTC: 11 s wait reproduced (release 19 failed/33 fired; branch 0/0); 10 plain runs green; running 23 answerAll mutants (/tmp/claude-0/rv/mutants.sh), then a downloader.js double-dispatch mutant for the 3 converted tests, findings, done
2026-12-26 12:52 UTC: claimed; merge f8dee678c checked (only the closing line resolved); next: own 11 s-wait harness (scratch) on 2c2fc1849, 6ed4935fe, 8709f5cd2, f8dee678c; 10 runs; mutants
2026-12-26 12:51 UTC: claimed. Next: the brief.

## Result

Done, blind, no blocker. Ready to merge: `claude/fallback-switch-without-type`, `f8dee678c` (PR 924, draft into `claude/release-v0`; not merged, as the row says).
Measured here (a 4-core cloud container, Node 22.24.0, default 10 s `decodeMs`; behaviour only; own harness, not the fixer's):
* 11 s wait before the exit: release `2c2fc1849`, `f238db911` and PR 924 before the fix `6ed4935fe` fail 19 checks, 33 deadlines fired; the fix `8709f5cd2` and the head `f8dee678c` 0 and 0.
* `f8dee678c` plain, 10 runs in a row: 10 green (12.2–12.5 s each, this host only).
* Each of 23 `answerAll` lines removed: 23 of 23 fire a deadline, 4 also fail the guard (the 19). The three tests moved to `keepingDecoders()` each fail a double-dispatch mutant in `downloader.js`.
* Only the test file changed (and the line doc); the release merge differs from the automatic one only in the conflicted closing line. CI on `f8dee678c` green.
Minors for the minors' row: m6 the guard misses a leak that only replaces a decoder (19 of 23 mutants pass the suite); m7 the plain pre-fix suite was 3 of 3 green on this host.
Rows and findings: `docs/queue/FALLBACK-SWITCH-WITHOUT-TYPE-FIX-REVIEW/` on `claude/work-ledger` (`e7f1fddb4`).
Plain words: each downloader test now answers the stand-in decoders it left waiting, so no leftover ten-second timer can fail the suite on a slow machine; reproduced here before and after, and undoing any one repair brings a timer back.
