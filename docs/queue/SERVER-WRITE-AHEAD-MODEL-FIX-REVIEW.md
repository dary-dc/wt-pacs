state: done
started: 2026-12-25 21:00 UTC
heartbeat: 2026-12-25 21:06 UTC
by: 21KEeg16
outputs: claude/work-ledger docs/queue/SERVER-WRITE-AHEAD-MODEL-FIX-REVIEW/ (findings.md, tests.md); reviewed claude/server-write-ahead 835ac5347, PR 904

## Plan
Blind review of `claude/server-write-ahead` at `835ac5347` (PR 904) against `e8c5036e5` and the merged `f238db911`.
Decided by the brief: B1 closed in the page and the trial's amendment; the unit test rerun and its mutant redone; m1-m5; nothing else changed.
1. Patch check: quinn-proto 0.11.19 unpacked as patched on the merged tree (`scripts/patch_crate.sh`); the review's `header_before_priority.rs`
   and the fix's `rank_reaches_the_queue.rs` run there; mutant: the requeue patch left out (both must send the old stream first); a second
   mutant: the requeue's push removed alone.
2. Diff the fix's own changes (`git diff f238db911 835ac5347` and `e8c5036e5..835ac5347` minus the release's files): only the brief's files.
3. Read the page's §§ answer, 1, 2, 3, 9, 10, 11, the drawing, design.md's Open line, list-with-a-bound §5 against B1 and the requeue as built.
4. m1-m5 each against its wording; server tests on the merged tree; comment budget, line-doc size.
Ends "ready to merge: branch, commit" or fix rows, with the owner's plain prose.

## Resume

2026-12-25 21:04 UTC: Done: tests+mutants (tests.md); page diff 6c77ebed0 read: B1 closed, figures recomputed (A 1118->1058, L +16%), m1-m4 in page, m5 not in the earlier Result; merge onto list-bounded 3bbd4736b conflicts in downloader.test.mjs only, line docs within size. Next: server tests on 835ac5347 (running, scratchpad st-*.log), findings, done.
2026-12-25 21:03 UTC: Done: tests rerun + 3 mutants (docs/queue/SERVER-WRITE-AHEAD-MODEL-FIX-REVIEW/tests.md); upstream requeue_stream_priority fails under the release's patch (minor). Next: read page diff 6c77ebed0 vs B1/m1-m5, nothing else changed, server tests, findings.
2026-12-25 21:00 UTC: claimed. Next: the brief.

## Result

No blocker: B1 closed. Ready to merge: `claude/server-write-ahead`, `835ac5347` (PR 904, into `claude/list-bounded`; one test-file hunk to resolve). Not merged, as briefed.
Measured (quinn-proto 0.11.19 as `patch_crate.sh` patches it at `835ac5347`): the first review's test now sends the new stream first in both orders, and the fix's test passes. Three mutants fail: the requeue patch reversed (head-first case, and the raise case alone), and the requeue re-pushing at 0.
Read: the page, `design.md`'s Open line and `list-with-a-bound.md` §5 state the order as built: it holds with the release's patch, RETURN may raise, and the trial merges the release tip before R and LR. Derived figures recomputed: A 1 118 → 1 058 ms and L +16 % at cellular p50 2.15 MB, the only cell of 24 the depth revert moves. m1–m4 are in the page.
Nothing else changed past the merge: merge follow-ups in tests and one lab-only tally filter. Server tests pass (default, lab-levers). Comment budget ok. Line docs within size on the merge onto `claude/list-bounded` `3bbd4736b`. The gate stops at its prerequisites (no WASM build), and CI did not run.
Minors in `docs/queue/SERVER-WRITE-AHEAD-MODEL-FIX-REVIEW/findings.md`: m1, quinn-proto's own `requeue_stream_priority` fails under the release's patch (pre-existing, not gated). m2, the first row's Result still says set_priority does not move a queued stream. m3, the lab tally now skips the exact's frames. m4, the conflict.
Scope: quinn's send order only, in unit tests; the order a browser accepts streams in is not read.
For the owner: the fix's claim holds. With the network library fix the release already carries, a newly jumped-to image goes out first, and so does a paused image raised again. Without that fix, both wait behind the old one. The design needs no new code for this. Only bookkeeping remains: one of the library's own old tests now disagrees with the patch, and one earlier status note is out of date.
Owner decision (unchanged): whether a begun frame may pause.
