state: done
started: 2026-12-28 02:26 UTC
heartbeat: 2026-12-28 02:30 UTC
by: F2WV1D9p
outputs: claude/work-ledger f616d88adf (findings, notes); reviewed PR 1084 at 46fc6ec148, ready to merge, not merged

## Plan

Decided: a blind review of FIX-2 on `claude/iphone-scheme-check-stall` (PR 1084) against its parent before the row
(`09b9163989`); nothing is run on a phone or the lab host, no new CI run. In order, simplest first:
(1) the diff from `09b9163989` to the tip: only the page, its run folder for m1, the line doc; anything else is a finding;
(2) visit 9's figures recomputed by my own script from `runs/52200230052-*/` rows (relay.log, path.jsonl, server.out, ps),
not the row's script: each new number on the page checked; the W/S/R outcome with n = 1; sample-gap range; verdict scope;
(3) m1: the committed folder compared file by file (sha256) with artifact 18011947406 fetched by `gh api`; if the artifact
cannot be fetched, the blocked step named and the rows checked for internal consistency only;
(4) m2: every bytes ratio on the page names its denominator. Line-doc size, comment budget, check_links.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-28 02:26 UTC: claimed. Next: the brief.

## Result

Ready to merge: `claude/iphone-scheme-check-stall`, `46fc6ec148` (FIX-2's work, PR 1084; blind; `docs/queue/IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-FIX-2-REVIEW/findings.md`). No blocker.
Holds, by this session's own script on run 52200230052's committed rows: visit 9's figures (3.055 s silent, `ask written` 0.514 s after the ask, 0.277 MB/s for 3.1 s at cwnd/RTT 1.2 to 6.8 MB/s, 0 lost, gaps 1.134/0.587/1.377 s, median 0.525); sample-gap range 0.259 to 0.525 s; "S at its edge, n = 1" against the table; the duplicate reading labelled theory.
m1's 82 files are sha256-identical to artifact 18011947406 (run 52195231955). m2: every ratio names its denominator. Only the page, that folder and one line of `docs/lines/app.md` changed; links 3 unresolved (the base's), comment budget ok.
m1 (minor): "over all 1 260 asks … up to 4.4 s" counts 1 260 of 1 263 within a 5 s window; two asks in relay session 20 waited 5.17 and 5.71 s. No outcome moves. Sent by dated notes to SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES (editing that section now) and its review.
The tip's two later commits (8e1d6933d4, 0ff7ceecea) are that row's, not reviewed here. Merged onto `claude/release-v0` the PR conflicts in `lab/viewer-shell/serve.sh`, and app.md and native.md go over 12 288 bytes. Both were already so at FIX-2's parent; whoever merges resolves them.
Gate not run (the review pushes no branch); CI not run. Line doc unchanged: no output branch.
Fixtures: `dbts_a1`, iOS 27.2 simulator, one GitHub macOS runner, loopback relay; behaviour only, no iPhone's time.
In plain words: the fix row was asked to write up the one moment in the follow-up run when the page gave up on a connection whose data was still trickling in. It did, and every number in that write-up comes out the same when recomputed from the saved logs. The earlier run's logs it added are an exact copy of what GitHub kept. One side figure, how late the server's longest reply to a request came, is slightly understated (4.4 s where two came at 5.2 and 5.7 s). The fix goes to the row already rewriting that paragraph. Nothing else needs doing before the merge.
