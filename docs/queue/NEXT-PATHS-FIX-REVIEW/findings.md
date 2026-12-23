# NEXT-PATHS-FIX-REVIEW: the corrected NEXT-PATHS page, read blind

Reviewed 2026-12-23 by a session that wrote none of the page, its review or its fix. Read: `git diff 00c5dd441^ 00c5dd441 --
docs/queue/NEXT-PATHS/page.md` (the fix's only file), `docs/queue/NEXT-PATHS-REVIEW/review.md` (B2, m1, m4), and every source the
changed sentences quote: the status files of HTJ2K-TRANSPORTS-RUN, HTJ2K-TRANSPORTS-RUN-FIX, MIGRATING-CLIENT-DESIGN,
SHORT-TRANSFER-GAP-FIX, WEBSOCKET-FALLBACK(-FIX)(-REVIEW), WEBSOCKET-CLOSE-LAG, DAV1D-ON-NEED(-FIX), DISK-READERS-PLAN,
KEEP-AHEAD-DEPTH(-FIX) and `docs/queue/DONE.log` on the ledger at `bf7be7ecd`; `docs/transport/evidence/h3-fetch.md` §C3 again
and `fill-cut-cost.md` at `524e57ed0`; PRs 603, 641, 649, 650 by the API (all open drafts into `claude/release-v0`). Nothing run.

## Verdict

**No blocker.** B2, m1 and m4 are closed; every hunk of the diff is one of them or the dated note; the list, its order, its
rows and every unchanged cell are byte-identical (path 1's question and next-step cells checked by hash). Nothing to merge: the
page lives on `claude/work-ledger`, where the fix pushed it.

## The review's items

* **B2, closed.** §5 no longer says "never slower". Its new words match the rows: single frames and small transfers S ahead
  (SMALL-XFER-CAUSE, quoted in path 1); "The 34 MB fill now favours W (+6 to +8 %)"; the fill during an ask "+11.4 % … not
  decided" (run 1) and "+14.8 % … S worse" (run 2), found verbatim at `h3-fetch.md` l. 271 (`524e57ed0`), so "in one of two
  runs" is right. The 1.6–2.7 s is no longer the saving: path 1's gain and §5 give the unmeasured noticing plus a half-received
  frame, the MIGRATING-CLIENT-DESIGN quote verbatim in its status file, the `fill-cut-cost.md` quote verbatim at l. 153
  (its plain-words section; the page labels it a derived counterfactual on the relay, as the source's own scope says).
* **m1, closed.** The seven rows named done before the page are done before 22:17 in `DONE.log` (02:26 to 18:38); the six
  named done after it are all after (22:18 to 01:43). Each quoted result found verbatim in its status file: HTJ2K-TRANSPORTS-RUN
  ("Fill: WT ties H3 and beats HTTP/2 and WS", the jump line with "×0.30–0.55", "our server finishes frames it has already
  started before answering", "outcome C on every lossy form", "no contender won outright, so nothing changes yet"),
  HTJ2K-TRANSPORTS-RUN-FIX ("98-100 % of QUIC visits overflow > 5 000 packets, median share 0.48-0.52", at 150 ms),
  WEBSOCKET-FALLBACK, WEBSOCKET-CLOSE-LAG, DAV1D-ON-NEED, DISK-READERS-PLAN ("Nothing timed"), KEEP-AHEAD-DEPTH (Outcome Z,
  provisional; its fix at 19:38 says "Outcome Z stands, provisional"). The fix rows done before the page change none of the
  quoted numbers (DAV1D-ON-NEED-FIX: "No rerun: the view's cold path is unchanged"). §3's new count (3b, 6, 9, 11, 13b's E
  run, 10 half; 5, 7, 8 queued) agrees with rows 5, 7, 8 still reading "queued" for rows done after the page.
* **m4, closed.** "for free" is now "at little server code (*theory*)".

## Minor (wording; no fix row, per §Rules of this file)

* **m1.** Path 1's gain cell now opens mid-phrase, "at a handover, not the whole re-dial: …": the old head ("no re-dial") went
  and no subject replaced it. Suggest "the noticing and a half-received frame at a handover, not the whole re-dial: …".
* **m2.** §5: "The WebSocket fallback is already built and awaiting review". WEBSOCKET-FALLBACK-FIX-REVIEW ended at 21:42,
  before the page, with "ready to merge: claude/websocket-fallback-build, 52cdc7db3"; it awaits the owner's merge, not a review.
* **m3.** Row 9 quotes "S0 ÷ W − 1 **−5.4 %**" where SHORT-TRANSFER-GAP-FIX writes "S0 ÷ W − 1 **−5.4 % [−5.7, −5.2]**"; the
  interval is dropped inside the quotation marks without an ellipsis (the WP quote beside it uses one).
* **m4.** Path 1's overflow caveat ("there some differences may be the senders and not the protocols") omits the source's next
  clause, "WT against H3 is one sender": the jump gap of WT against H3 is not a two-sender artefact, which is the comparison
  path 1 rests on.
* **n1.** §5's "which can be fixed without a second way of sending" is unlabelled; ONE-DOWNLOADER and EXACT-PAUSES-FILL had
  measured nothing when the page was written (theory). The review's own plain words carry the same phrase.

Fixtures and limits: documents only, at the commits named above; every number is its source's, on its source's fixtures
(lab host and two cloud runners for `h3-fetch.md`; the relay for `fill-cut-cost.md` and HTJ2K-TRANSPORTS-RUN; a namespace rig
for SHORT-TRANSFER-GAP-FIX; headless containers for DAV1D-ON-NEED and WEBSOCKET-FALLBACK); nothing measured here.

## For the owner, in plain words

The corrected summary now says what the measurements say: HTTP/3 is faster on single pictures, ours is a little faster on the
big series load, and the time a phone would save when it leaves Wi-Fi is not measured and, by theory, is less than the whole
1.6–2.7 s wait. The finished rows it used to call "queued" now carry their results, each quoted correctly. Five small
wording slips remain (listed above), none of which changes a conclusion. No decision needed.
