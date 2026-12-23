state: done
started: 2026-12-23 14:15 UTC
heartbeat: 2026-12-23 14:19 UTC
by: kz4MqZGD
outputs: findings docs/queue/PHONE-ROWS-READER-FIX-REVIEW/findings.md (claude/work-ledger); PR 745 not merged (840c6951b); PHONE-ROWS-READER-FIX-2 appended

## Plan

Decided by the brief: a blind review of PR 745's fix (`claude/phone-rows-reader`, 840c6951b) against
`docs/queue/PHONE-ROWS-READER-REVIEW/findings.md` B1, M1. Steps: (1) the diff 7a7e53a6a's parent..840c6951b read against
B1 (grouping by the cycle's logged cellular presence, §5.3) and M1 (fills as the client writes them, two frames in flight);
(2) the tests run, `emulated_rows_test.py` unchanged and green; (3) the mutants redone from my own copy of the code, the
review's and fix's `mutate.py` rerun, plus mutants of my own on the new key; (4) one wait recomputed by hand; (5) nothing
outside the brief changed (`git diff --stat`), the simpler form looked for; (6) the scratch merge onto
`claude/switch-wait-first-ask` and the line-doc size step. Ends "ready to merge: branch, commit", or blockers' fix row
and review appended. Nothing runs on a phone or the lab host.

## Resume

2026-12-23 14:18 UTC: findings pushed (B1: non-straddling fill rounds counted; m1-m5); next: append FIX-2 and its review to the queue file, then done
2026-12-23 14:15 UTC: claimed. Next: the brief.

## Result

Done: I reviewed the fix to PR 745 (`claude/phone-rows-reader` at 840c6951b) without having written any of it. B1 and M1 are both closed, but I found one new blocker, so the PR is not merged. PHONE-ROWS-READER-FIX-2 and its review are appended. Findings: `docs/queue/PHONE-ROWS-READER-FIX-REVIEW/findings.md`.
Checked (measured):
* The diff touches four files, all inside the brief.
* Each line carries the cellular presence its cycle logged, and both tables group by ask and presence.
* Fill fixtures now have the shape the client writes. I recomputed frame 8's 100 ms wait by hand.
* Tests: all three pass.
* Mutants: the fix's script killed 20 of 20, and the first review's script 14 of 14 that apply. I wrote ten of my own: 5 live.
* On 320 emulated runs the reader equals the committed `runs.tsv` in all 320.
* The scratch merge onto `claude/switch-wait-first-ask` is clean; the comment budget and the line-doc size pass.
B1 (new): §5.3 counts a fill round only when a frame straddles the switch. `phone.py` logs `straddles` and reruns such a fill once, but the reader never reads `straddles`. A second attempt that also fails to straddle is counted with the next frame to land after the switch. `demo/` shows this: a 500 ms wait counted.
m1–m5: test gaps only, among them a C0 pairing, the land median, and a tie at the switch where the reader and `straddled()` disagree.
Gate: stops at its WASM prerequisite here (`gate.log`). I ran the touched steps by hand (`hand-steps.txt`).
Fixtures and limits: hand-made rows and GitHub-runner emulated rows (`lost-0` cells, Wi-Fi lost only, switch at the netlink time). These show behaviour only: no time here is a phone's, and no phone rows exist yet.
For the owner: the reader now sorts rounds by whether mobile data was really up, as agreed. But it still counts a fill round where no frame was in flight when Wi-Fi dropped, and the agreed rule leaves those rounds out. That could move the verdict, so a small fix row is queued. Nothing for you to decide.
