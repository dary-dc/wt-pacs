state: started
started: 2026-12-24 05:59 UTC
heartbeat: 2026-12-24 06:02 UTC
by: WpXAVErv
outputs: (none yet)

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

2026-12-24 06:02 UTC: Claims rerun: downloader test passes, 3 downloader mutants fail it; clause passes ts and ws (wasm not built here), ws markClosed removed fails it, a ts markClosed on a cut fails it. Next: port branch 6204ea562 diff, run 51518750435 rows recomputed, native claim, type-check, merge onto release-v0 + gate --quick.
2026-12-24 05:59 UTC: claimed. Next: the brief.

## Result
