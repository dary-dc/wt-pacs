state: done
started: 2026-12-24 05:59 UTC
heartbeat: 2026-12-24 06:05 UTC
by: WpXAVErv
outputs: docs/queue/TRUNCATED-FRAME-OWED-REVIEW/findings.md (B1, m1); TRUNCATED-FRAME-OWED-FIX and -FIX-REVIEW appended; PR 810 not ready to merge

## Plan

Decided: a blind review (§Reviews, code) of TRUNCATED-FRAME-OWED (by s3ZiR2hP): PR 810 `claude/truncated-frame-owed` 915c790df
into `claude/release-v0`, the trial fix `claude/truncated-frame-owed-port` 6204ea562, the rerun's evidence on
`claude/truncated-frame-owed-run` b97bb5ba3 (run 51518750435). Steps: (1) the diff against its base, nothing outside the brief;
(2) the claims rerun here: the downloader test and the contract clause, each passes on the fix; (3) the mutants redone
(old fail path back; ws markClosed removed; the port's markClosed removed); (4) the simpler form looked for, against options
(a)/(b) and the rule "no flag"; (5) the run's rows recomputed with its verdict script, the claim kept to its fixtures
(behaviour only); (6) the native-client sentence checked in `client/native`; (7) a merge onto `claude/release-v0`'s tip in a
scratch tree, the gate as far as this container runs it (named), the line-doc size step. Ends "ready to merge: branch, commit"
or fix rows with their reviews.

## Resume

2026-12-24 06:03 UTC: Port tree 6204ea562 read (one markClosed line + 1d6f2eec4's); run 51518750435 success, verdict.py port recomputes verdict.jsonl identically, 6/6 painted exact once; native has one dial (main.rs:127). m1: the run branch's 'went whole into the dead link (1.000)' contradicts 88b308072's retraction on claude/app-change-frame-owed (merges clean). Next: gate --brief --quick on claude/truncated-frame-owed 915c790df (already on release-v0's tip), log to /tmp/wt-ledger/docs/queue/TRUNCATED-FRAME-OWED-REVIEW/gate.log.
2026-12-24 06:02 UTC: Claims rerun: downloader test passes, 3 downloader mutants fail it; clause passes ts and ws (wasm not built here), ws markClosed removed fails it, a ts markClosed on a cut fails it. Next: port branch 6204ea562 diff, run 51518750435 rows recomputed, native claim, type-check, merge onto release-v0 + gate --quick.
2026-12-24 05:59 UTC: claimed. Next: the brief.

## Result

Done: one blocker, not ready to merge. PR 810 (`claude/truncated-frame-owed` `915c790df`, on `claude/release-v0`'s tip `8d8f81d40`):
- B1: the gate's link step fails. `scripts/check_links.py` cannot resolve `docs/CLIENTS.md:359` because the page it names is not on the release and no commit is named beside it. TRUNCATED-FRAME-OWED-FIX (name the commit, one line) and its review are appended.
- m1 (a minor, wording only): the rerun's page on `claude/truncated-frame-owed-run` still says the frame "went whole into the dead link (1.000)". `88b308072` retracted that on `claude/app-change-frame-owed`, and the two merge without conflict.
Rerun here: the downloader test passes, and each of its 3 mutants fails it. The clause passes on TS (87 clauses) and WebSocket (72): WebSocket's `markClosed` removed fails it, and a TS `markClosed` on a cut fails it. Type-check passes, and so do the TS tests, the comment budget and the line-doc sizes.
Run 51518750435 recomputed: `verdict.py port` reproduces `verdict.jsonl` exactly. Slice 20 is painted exact, once, in 6 of 6 changes, at 1.97–2.00× the bytes (measured at the stand-in's bucket).
The port's fix is the one line claimed. The native client dials once (`main.rs:127`), so the claim about it holds.
The simpler form: the PR changes no product code (a clause, a test, docs); nothing simpler than option (b) was found.
Not run: the WASM client (not built here), the browser rigs, the full gate (`--quick` stops at its prerequisites; log in this row's folder).
Fixtures: Node 22 fakes in this container; for the run, `dbts_a1` (56 frames) on an Android 16 emulator, WebView 133, a TCP relay stand-in. Behaviour only.
For the owner: the fix is right and well tested. A page that loses Wi-Fi mid-frame now asks the frame again and shows it intact. One docs line points at a page that is not on the release branch, so the release's checks would fail. A one-line fix row is queued; after its review, the PR is ready to merge.
