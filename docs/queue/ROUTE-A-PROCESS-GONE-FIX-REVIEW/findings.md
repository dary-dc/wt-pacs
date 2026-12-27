# ROUTE-A-PROCESS-GONE-FIX-REVIEW: findings

Blind review, 2026-12-27, of `claude/route-a-process-gone` `4003359539..ed2e2f31e` (PR 1077 into `claude/app-docs-gather`)
against ROUTE-A-PROCESS-GONE-FIX's brief and `docs/queue/ROUTE-A-PROCESS-GONE-REVIEW/findings.md`. Read: the committed
rows and relay logs of runs 52175369409 and 52171554385, the iOS job's log of 52175369409 (job 161341631115), the diff.
Nothing rerun on a runner. Merged tree (`claude/app-docs-gather` + `ed2e2f31e`, scratch only): `check_links.py`,
`comment_budget.sh`, the line-doc size step.

## What holds

* **The amendment before the run.** §3's iOS fill cell rewritten at `57e8cb63f` (committed 21:06:16 UTC), old words quoted
  in §3's *Changed after*; the first run on the new cell, 52171554385, started 21:06:47 on `b71338bdd`; the counted run,
  52175369409, 21:38:39 on `a9602d9f7`. §3 not changed after `57e8cb63f` but for its own date (see m1).
* **Each iOS fill death mid-wire** (*measured*; recomputed by a separate reader from the relay log and the rows' `at` and
  the shell's "content process terminated" times, not with `gone_read.py`):

  | round | first frame to that page life | kill after it | death after the kill | sent at the kill | sent by the death | sent again after |
  |---|---|---|---|---|---|---|
  | 1 | 1798408392.769 (session 1) | 4.69 s | 0.48 s | 28 | 31 | 31 of 31 (session 2) |
  | 2 | 1798408519.124 (session 5) | 2.65 s | 0.22 s | 30 | 33 | 33 of 33 (session 6) |
  | 3 | 1798408778.496 (session 9) | 1.23 s | 0.19 s | 17 | 18 | 18 of 18 (session 10) |
  | mutant | 1798409208.833 (session 1) | 3.60 s | 0.12 s | 20 | 20 | 0 (no new page) |

  Each dead life's last frame precedes the death; the next session opens after it and is sent all 56. The page's 28/30/17,
  31/33/18, 20 and "1.4 to 5.2 s" (death after the first frame: 5.17, 2.87, 1.42 s) agree.
* **The two fills with no slice asked back.** Frame 17 (the first visit's slice 18) reached the page 1.04 s before the
  kill in round 2 and 5 ms after it in round 3, against 2.3 s in round 1, which was asked back; the shell stores a slice
  only from a paint, polled each second (`Shell.swift` `track`, `gone`, *read*). The page's *derived* "no slice stored
  yet" is consistent with the wire.
* **Nothing else changed.** The diff: the page, `docs/app/README.md`'s row, `ios/gone.sh` (the container read once an
  install, the wait on the relay's log), `gone_read.py` (a reader of the frames at the kill, the Android mutant's note),
  committed rows and `mutant-crash.txt`. No workflow, Android or shell code touched.
* m1–m5 of the earlier review: each closed as worded (the cells changed, quoted; the mutant's crash lines committed and the
  reader's note; rings opened, a held ring *read*; the carrier's full path; the redial seen, cause unread).
* Merged tree: `check_links.py` 3 unresolved, the same 3 as `claude/app-docs-gather` alone; comment budget ok; every line
  doc within 12 288 bytes. CI's gate not run (the PR is not into `claude/release-v0`); the local gate not run here.
* The earlier figures of this arm: only `docs/app/README.md` l. 253 and the page carry them, both corrected.

## Minors (no fix row; for the row that gathers minors)

* m1. §3's *Changed after* dates the amendment "`57e8cb63f` (2026-12-27 21:15)"; the commit is 21:06:16 UTC.
* m2. §3's cell says the kill comes "as the relay sends that page life its first frame"; the kills came 1.23 to 4.69 s
  after it (the driver saw the line 0.7 to 2.2 s late, its log polled through `tail`, and killed 0.5 to 2.4 s after, the
  job's log "first frame to the page seen at"). Say the cell names the trigger and the table the kill's place.
* m3. The verdict counts "27 of 27 back on the same series", a reading §4 does not define (§4's *Back* is the slice
  asked back painted and equal to the kept one): by §4, iOS fill is back 1 of 3 and 2 of 3 not readable (no slice to ask).
  The table says so; the verdict and the README row could say "by §4, 25 of 27; 2 not readable".
* m4. *Results*' screenshots line omits `52175369409/shots/`.
* m5. "dialled again about a second later": 1.2 s in 52161237666, 0.26 s and again 0.18 s (two redials) in 52171554385.

## Verdict

No blocker. ready to merge: claude/route-a-process-gone, ed2e2f31e
