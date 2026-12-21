state: started
started: 2026-12-21 21:09 UTC
heartbeat: 2026-12-21 21:11 UTC
by: kpQJUKyi
outputs: (none yet)

## Plan

Decided by the brief: a blind review of the fix on `claude/local-link-cost` (PR 593, fix commit dab24ea08) against
`docs/queue/LOCAL-LINK-COST-REVIEW.md` §Findings; findings here; not merged; documents only.
1. Diff b49e5281b..tip; check each of B1, m1-m4, n1-n3 is closed as asked, and nothing outside the evidence file, its script
   and the line doc changed.
2. B1: re-read `websocket_basic_stream.cc` at 153.0.8010.0 (googlesource raw), run readsize.py and the branch's script; recompute
   the Android WebSocket band by hand; check §3's pasted output equals the script's.
3. Every new or changed source line re-read at its tag (n2 paths/lines, L9 quote re-fetched).
4. Check labels (derived/theory) kept; W1r/W1t thresholds consistent.
Checked by: each finding marked closed/open with the line that shows it; a new blocker only with its source line.

## Findings

Read 2026-12-21 against PR 593 at `dab24ea08` (the fix, diff from `b49e5281b`), by a session that wrote neither the study, its
review nor the fix. Source re-read as raw files at Chromium `153.0.8010.0` (googlesource `?format=TEXT`); Apple's page re-fetched
as documentation JSON; the bands recomputed by hand and by the branch's script; `readsize.py` re-run.

**Scope held.** The fix touches `docs/native/evidence/local-link-cost.md`, `local_link_cost.py` and `docs/lines/native.md` only.
Labels (derived, theory, measured) kept. `scripts/comment_budget.sh` passes on the branch.

**B1 closed.** At the tag: `websocket_basic_stream.cc:77-89` (32 KiB on Android, 1000 B small, 1 200 000 B/s), `.h:89`
(`rolling_average_window_ = 100`), `:304` `OnRead(base::TimeTicks::Now())` before `:309` `connection_->Read`, `:150-162` the
check from the oldest read's start. By hand: 6 x 262 144 / 2 GB/s + 105 x 50 us + 4 x 50 us + 3 x 100 us = 6.54 ms; the fill
1 135 reads, 189.5 ms, binds above 1 435 Mbit/s. The script's output equals §3's pasted block line for line. "27%" is 12%
(6.54/53.2). W1r predicts ~100 small reads after each gap then 32 KiB and is refuted only by 1000 B through a whole frame.
**m1 closed** (about 1.4 Gbit/s, the Android WebSocket's 1 435 after B1; iOS 1 898). **m2 closed** in §Answer, §2.1, §2.2, §3,
§5 M1t and the owner's paragraph. **m3 closed**: copies 6 x 5 MB/s / 2 GB/s = 1.5%; (153 + 76) x 50 us = 1.1%; about 3%.
**m4 closed**: W1t one threshold each (7 ms a frame, 190 ms for 34 MB = 1.43 Gbit/s). **n1 closed**: L9 now reads as the page
("Adopt the WKScriptMessageHandlerWithReply protocol when your app needs to receive JavaScript messages from a web view and
provide an appropriate response."). **n3 closed** (§1's coded-frame note; "262" gone).
**n2: the fix is right, the review was wrong.** At the tag `input_stream.cc:121` is `while (remaining_length > 0) {` and
`:151` is `env->GetByteArrayRegion(...`, as the study cites; `android_stream_reader_url_loader.cc:431`
(`base::ThreadPool::PostTaskAndReplyWithResult(`) now carries its path. `net_adapters.cc:17` (`kMaxBufSize = 64 * 1024`) holds.

**m5 (minor, new in the fix's passing correction).** The owner's paragraph: a 34 MB fill takes "a fifth of a second but for
iPhone's message pipe"; §3's next slow end is the Android scheme's 246 ms, a quarter of a second. *Fix:* "a quarter of a second".
**n4.** The script counts 100 reads of 1000 B after a gap (105 a frame); the simulation it cites gives 101 (106 a frame), as
§2.1 itself says: the slow end is 6.59 ms, not 6.54. Within "about"; no change needed.
**n5.** §2.1 says "32 KiB through a fill", the script counts the 100 small reads at the fill's start too (1 135 reads, not
1 038); the script is the more careful; the sentence could say "after its first 100 reads".

No blocker. Every finding of the review is closed or rightly argued; m5 is one owner-facing word. Not merged (the brief).

## Resume

2026-12-21 21:11 UTC: 2026-12-21 21:11 UTC: findings pushed (no blocker; m5, n4, n5); next: ledger done
2026-12-21 21:09 UTC: claimed. Next: the brief.

## Result
