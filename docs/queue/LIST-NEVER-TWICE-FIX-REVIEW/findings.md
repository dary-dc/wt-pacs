# LIST-NEVER-TWICE-FIX-REVIEW: findings

Blind review, 2026-12-31, of LIST-NEVER-TWICE-FIX (ledger `1b8f69235e`, `220bbefbad`, `1ac03b2c38`): `docs/queue/LIST-NEVER-TWICE/page.md`
and its `check/`, diffed against the reviewed `19b3fa6145`, by a session that wrote none of it, against the fix's brief and
[the review's findings](../LIST-NEVER-TWICE-REVIEW/findings.md). Fixtures: the page's checker only (3 frames, 3 views, 3 moves,
1 loss, 1 new connection, 2 frames on their way; wider 4 moves, 2 losses, 1, 3), run in a 4-core cloud container: orders of
events, never time or bytes. Nothing built; no phone, browser or lab host. Code read at `claude/ordered-list` `2b7c5af0da`.

**Verdict: holds.** Three minors, all wording of ways that are not proposed; no fix row.

## What was checked

* **The checker reruns exactly** (checked): `CUT=1 python3 -I orders.py` gives `results.txt` byte-identical, and
  `CUT=1 WIDER=1 python3 -I orders.py build 7-forget R-redial 6-count` gives `results-wider.txt` byte-identical. 7′ holds,
  36 085 states (wider 575 871); R holds, 10 619 (wider 57 049). §3's table matches them but for m1.
* **Both fixes caught by their faults put back** (checked): with `CUT=1`, `fault:7-cut-not-had` and `fault:R-cut-not-had`
  (B1) each find never, and `fault:7-forget-every-had` (B2) finds held and twice. Without the cut (rerun, `python3 -I orders.py
  7-forget R-redial fault:7-forget-every-had fault:7-cut-not-had fault:R-cut-not-had`): 7′ 26 777 holds, R 10 619 holds,
  the two B1 faults hold (so they are caught only by the cut, as the page says), and B2's fault still finds held and twice.
  7′ without the cut is 26 777, the count of the review's own `rev:7-forget-deferred`.
* **The checker is the page** (read): `cut` removes a frame on its way, spends a loss, and under 7′ adds it to the let-go
  set and sends the list; `send_list` moves into `forget` the frames of that set the list names. That is A's pseudocode line
  for line; B's cut re-dials, as B's line says.
* **The pseudocode is under twenty lines** (counted): A 15, B 7.
* **Nothing else on the page changed** (read, word diff `19b3fa6145..1ac03b2c38`): the dated note, §1's two rows, §2's R and
  7′ rows, the 7′ paragraph, §3's events, counts and faults, the BBR sentence, both pseudocodes, the two §4 lines, the limits
  and the owner's note. The answer, both proposals and the recommendation are unchanged.
* **Sources** (read at `2b7c5af0da`): `bytesAgain` at `downloader.js` l. 825–828 is what m1's paraphrase says;
  `docs/WIRE.md` l. 33–36 verbatim; `BbrConfig` in `server/src/transport/loss_bound.rs` l. 10.

## Minors

* **m1.** §3's row "(b) 3a, named while begun" gives "held, twice; never"; the rerun finds "held, never, twice, unwanted":
  the cut adds "unwanted" too. The note "\"; never\" marks a fault that only the cut adds" should cover it.
* **m2.** §2's *never* column still says "no" for ways the cut now breaks (0, 2, 3a, (a), (b)), and 6's "no, **only if** …
  (checked)" is now contradicted by §3's "never". §3's note explains it; §2 could say "no, without a cut" for those rows.
* **m3.** §3's faults line gives B2's fault as "held, twice"; with `CUT=1` it also finds never, from the cut, which that
  fault has no rule for. Right without the cut; say which.

None changes a verdict: the rows they touch are ways not proposed. Per the rule for doc-wording minors, no fix row; the
row that gathers minors can take them.

## For the owner

The fix does what the review asked and nothing more. I reran the program that tries every order of events and got the
same results to the byte. With both corrections, neither proposal loses a frame or sends one twice in any order the program
tries, including a frame that fails on its way. When I put each old mistake back, the program finds it, and the cut-frame
mistake shows up only once the program is allowed to cut a frame, which is the point. The recommended design's page rules
are still fifteen lines, the other's seven. Three small wording slips remain in the table rows for designs nobody proposes.
They change no decision. Nothing was built or run on a real link.
