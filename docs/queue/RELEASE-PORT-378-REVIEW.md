state: done
started: 2026-12-02 11:46 UTC
heartbeat: 2026-12-02 12:10 UTC
by: 6cuPisbr
outputs: PR 463 merged --no-ff into claude/eval-release at ff9e732dc (merge), line doc 9be698166; findings in RELEASE-PORT-378-REVIEW/findings.md (NOT in PR 463's body: the edit was refused by this session's permission check); mutants.{py,jsonl}, bench.jsonl, gate-{1,2}.log
## Resume
Done. Owed: findings.md pasted into PR 463's body, and PR 463 closed as merged at ff9e732dc. Both are GitHub writes this
session was refused; a session or the owner allowed to edit PRs does them.
## Result
1. PR 463 reviewed blind: **no blocker**. The code matches design.md §Decided: at most one re-ask, only on err.lost,
   1 s later, ended by leaving the frame; a refusal, a digest mismatch or no digest never re-asked.
2. PR 452's transport half holds with survival on, the product's only setting: a deadline, the stall watch or a closed
   session resumes, and spent re-dials fail the ask lost; the re-ask re-dials through live(). Survival off (tests only)
   fails a deadline plainly. Noted for a later row: a stream reset on a live session is not counted lost (PR 452's).
3. Merged cleanly onto 771e18524, the cache (PR 458) included. The cache sits inside the downloader, so the re-ask
   already goes through it.
4. Tests 53/53 on the merged tree; 51/53 with the release's controller. Mutants 7 of 7 killed (no. 4 by a hang).
5. Timing (measured, node 22.23.5, ABBA 30 x 2000 presses, idle 4-vCPU container): 1.01-1.03x, +0.02-0.08 us a press,
   A/A 1.00. Only the exact ask is touched: not a product slowdown.
6. Full gate on ff9e732dc: GATE OK in 435 s, decoders' Docker rebuild and absence checks included. Skips as gate-2.log.
7. Fixtures and limits: node unit tests and a micro-bench on a scripted fake exact client; no browser lost session,
   no real link, no phone; PR 378's blackout not re-run.

For the owner, in plain words: if you press l and the connection has dropped, the viewer no longer says "Lossless
check failed" at once. It waits a second and asks once more while you stay on the slice. A refusal or a wrong
checksum is never asked again. It is now in the release branch. Owner question, carried: is one re-ask enough?
