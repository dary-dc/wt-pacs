# LIST-PROPOSAL-FIX-REVIEW: findings

*Blind review, 2026-12-26, of `docs/queue/LIST-PROPOSAL/page.md` at `94b4a3dd8` against its parent `fbd297dcf`
(§Reviews of `queue-measure-2026-12-22.md`): B1, B2 and m1–m5 of `docs/queue/LIST-PROPOSAL-REVIEW/findings.md` closed as
they ask, nothing else changed. Nothing timed here. Read against: `docs/design/evidence/list-with-a-bound.md` §§5, 9 and
`list-every-gesture.md` §1 on `claude/list-every-gesture` `aedff3378`, its rows `lab/want-message/rows/bounded-second.jsonl`
and `bounded-small.jsonl`, `client/transport/downloader.js` at `aedff3378`, `docs/queue/ORDER-CLAIMS-CHECK/page.md` at
`f8707e842`.*

**Verdict: no blocker; B1, B2 and m1–m5 closed; one minor.** The diff (72 insertions, 34 deletions, one file) touches only
the first line, a dated correction note, §1's server paragraph, §2's net line, §3's definition of x, its opening, JUMP,
SMALL and BURST rows and the passed-stops paragraph, §4 losses 1 and 5, §6 steps 2 and 3, a step-against-step sentence,
§6's build rule and §7: each traces to a finding. Nothing outside them moved.

## Each finding

* **B1 closed.** Loss 1 is "unrepaired, its cause open" in the first line, §4, §6 steps 2 and 3, the build rule and §7.
  The counts are the source's (§9 *The second dial*: "In 11 of 62 L visits at r40, 4 of 36 LR and 8 of 36 R, and in none of
  A4's, A\*-bound's or B's (0 of 160) nor at r150 in any arm"). R's opening re-read: every R row in both files has
  `opts` `{"askDepth": 1|2|3|9, "uncountPastAsks": true}`, no `wantOnWire`; `downloader.js` line 1127 sends
  `openingWant()` only under `cfg.wantOnWire` (**read**).
* **B2 closed.** Every bounded *list* cell now quotes LR with L beside it; each recomputed from §9's table: JUMP 899 / 1 010,
  BURST 1 616 / 1 882 (0.376 → 0.38 of A4's 4 294; 0.705 → 0.71 of A\*-bound's 2 668), SMALL jump 248 / 1 185 (1 185 ÷ 794 =
  1.49), fill 12 504 / 13 500 (0.93 / 0.53 of A4's). §1 now reads the arm table right (L: the walk, a begun frame finishes,
  neither raised nor reset; LR: ranks, raises, resets a frame with no byte sent), and LR ÷ L is no longer read as the
  reset's worth; the rows agree (L `{"wantOnWire": "lessArriving"}`, `underCwnd` true; LR `{"wantOnWire": true}`).
* **m1 closed.** ORDER-CLAIMS-CHECK's table: list passed stops "7 (13, 8)", last stop "1 (2, 2)", ships 4 and 4; the page
  now says 8–13 and 4 → 2 at the bound's operating point (**model**), 7 and 4 → 1 at four ahead.
* **m2 closed.** −142 + 50 + 15 = −77; server −117 + 41 + 20 + 15 = −41 (**derived**).
* **m3 closed.** The 142 / 117 named C+'s count on an earlier base, not recounted at `2c2fc1849`.
* **m4 closed.** 248 ÷ 146 = 1.70; each step's test now read against the step before.
* **m5 closed.** x defined as bytes unseen in that gesture, with TURN-CLOCK's tie.

## Minor

**m1. "The order, not the message" says more than the rows.** §4 loss 1: "the candidate the rows leave is the order, not
the message (**theory**, untested)". R re-dialled with today's opening, so the `?want=` opening is not *needed* for a
second dial; it is not shown absent from L's (11 of 62, the most), whose server does not raise ranks above 0 (§9 names
"R's and LR's" ranks only). The rows leave both: a server ordering by the want common to all three, and the opening for
L and LR. Labelled theory and caught by steps 2 and 3's "any second dial in 60 visits", so it decides nothing; a wording
fix for the row that gathers minors (§Rules of this file, *a line doc over its size*).

## Merge

Nothing to merge: the page lives on `claude/work-ledger` at `94b4a3dd8`, no branch, no PR. LIST-IN-THE-PRODUCT-BRANCH,
which reads the page "as its review leaves it", may start from it.

## For the owner, in plain words

The corrected proposal now says what its own tests showed: the slow, restarted first openings on the short line are not
explained, and keeping today's way of opening does not cure them, since a test arm that already opened today's way had them
as often. Its "list" figures now come from the full list it proposes, and they barely move. The other small corrections
(how long skimmed-past images wait, one line count, where the small-image gain comes from) are in. One sentence still
leans a little too far in blaming the server's new ordering alone; that is a guess, labelled as one, and the first build
step tests for it anyway. Nothing blocks the next step, which builds the list on a branch for you to adopt or refuse.
