# The keep-ahead depth, reviewed blind with an advocate for each K

Reviewed 2026-12-22 by a session that wrote none of the work: `claude/keep-ahead-depth` at `155ce6e33` (PR 656),
`docs/client/evidence/keep-ahead-depth.md`, rows `lab/keep-ahead-depth/rows/`. Labels: (M) recomputed from the rows,
(D) derived from the code, the rig or a cited document, (T) theory.

## 1 · Order (§Reviews: the page before the first counted run)

| commit | pushed (GitHub's activity log) | holds |
| --- | --- | --- |
| `c767208e5` | 16:45:31 | §1 decision and outcomes, §2 theory, §3 candidates, §4 protocol, §5 predictions |
| `7da6f9951` | 17:02:21 | §4's *Run* amendment (pinning, voids), `summary.py` |
| `b5cc849c0` | 17:03:15 | `summary.py`'s never-shown column (analysis only) |
| `7c30a56df` | 17:04:05 | §7 re-check, its predictions, `cap-arm.patch` |
| `64d0484a5` | 17:04:12 | first counted rows |

The first counted row's `t` (written at the visit's end) is 17:02:30.476; visits are about 18 s apart, so round 1's
first visit began about 9 s before `7da6f9951` was pushed (n1 below). §1 to §5 are unchanged after `7da6f9951`
(`git diff 7da6f9951 155ce6e33` removes no line of the page). The re-check's first row (18:15+) follows §7's push. **Met**,
with n1.

## 2 · The rows are what the page says (M, `recompute.py`, its own reading, not `summary.py`)

`rows.jsonl`: 240 visits, rounds 1 to 8, 3 void (round 1 NS SCROLL; round 6 N and N2 SIL30), none failed; every cell's
step count as §4 names it (49, 49, 49, 1, 31). `recheck.jsonl`: 96 visits, rounds 11 to 18, none void.
Every median in §6 and §7.1 (wait and MB, every arm and cell) recomputes exactly. The slow-mode counts (a jump of
900 ms or more; no jump falls between 877 and 1 028 ms) recompute: §6 N 1, N2 3, W 3, NS 6, WS 5, K2S 4; §7.1 N 4,
N2 4, NS 5, K2S 4, WC 5, K2C 3. Fisher one-sided, §6 stop arms 15/24 against 7/24: p = 0.021. The fill medians, slow
3 966 against fast 3 667 ms over both runs: recomputed. Raw: [`recompute.txt`](recompute.txt).

**Two discrepancies, neither moving a verdict:**
* **m2.** §7.1's "the fast mode's median" is the upper middle of an even count: K2S 697 (median 682), N2 611 (601),
  N 585 (584). The K arms' fast-mode gap to N becomes 69 to 98 ms in the re-check; "60 to 110 ms" still holds. The page
  also leaves the mode split unnamed (900 ms reproduces it).
* **m3.** "Arms with a stop of any kind 29 of 48 (K2C 3 of 8)": 29 of 48 leaves K2C out. With it, 32 of 56 against
  15 of 40, one-sided p = 0.045; without it p = 0.027. The text must say which.

## 3 · Inside the fixtures

The verdict, §8's scope and *Where it holds* name one series (`dbts_b1-q8-g8`), one link, the container, headless
Chromium, software decode, no phone. §2's table is labelled theory beyond `dbts_b1`. The plain-prose paragraph says
"a volume like this one". **Met**, but for m1: the jump's cost is quoted as a property of K when it is set by the
relay's queue, a fixture (§4 below).

## 4 · An advocate for each K (is any arm below its best?)

* **W (10 s, no stop).** In the jump's fast mode W is 80 ms behind N (§6). (D) The asks are ranked, so the jump's
  frames go first at the server; what is ahead of them is what already sits in the bottleneck. The rig's relay holds
  170 packets, "a 100 ms queue at that rate" (`run.mjs` line 19), and on this link the product's sender keeps it full
  (BBR's overflow at the bottleneck, `docs/transport/transport-conclusions.md` lines 193 to 224; here the relay's
  `overflowed` counter reaches 10³ to 10⁴ datagrams a visit while a fill or a keep part runs, 0 in N's JUMP median).
  So W lost the jump to the link's standing queue, not to its own code: **m1**, the 80 ms is the fixture's queue depth,
  and on a phone link it is that link's standing queue — larger on a deep radio buffer, smaller under queue management
  (T). The verdict is unchanged; its reason and scope are not.
* **WS, K2S (with the stop).** Lost partly to the stop's spare set, which the page found itself (§7) and re-checked
  once as WC and K2C, pre-registered. Done as `CLAUDE.md` §Measurement asks.
* **K2C (2 s, capped stop).** Passes §1 by the median (−35 ms) only through fewer slow-mode visits; its fast mode is
  +87 ms (m2's median), the same queue as W's. Not proposing it is the reading the rows support. Agreed.
* **A number of frames or of MB; the rest of the series under a size.** At one link rate these are a number of
  seconds; on `dbts_b1` at 20 Mbit/s the rest (16 MB) is under 10 s of link (D). Folded into K2S and WS correctly; what
  separates them is across rates, which one link cannot show and the page says so.
* **K only while the reader moves one way — culled on a wrong derivation (B1).** §3 drops it because "on every cell
  below the reader moves one way or jumps, so it equals its parent K". In the JUMP cell the reader has not moved at all:
  `run.mjs` `JUMP: { afterMs: 500, path: [N - 1], dwell: 0 }` — still from the open to the jump. A K gated on a
  one-way move has nothing kept in flight there and equals N (T): no queue in front of the jump. On SCROLL and RETURN
  the reader moves one way from the first step, so it keeps what its parent keeps from then on; on SIL17 and SIL30 it
  loses the 3 s still period's keep, and at 300 ms a step it has keep running for 2.1 s (steps 1 to 8) before the
  silence: whether that covers frames 16 to 18 is a measurement (T). By §1's letter this candidate could pass; by the
  brief's "a jump while keeping" its fair cell is a jump made during a one-way move, where theory predicts W's queue
  cost. The page left it "for the review's advocate"; the advocate cannot settle it by reading, and `CLAUDE.md` §Measurement
  eliminates a candidate "only on a sourced hard constraint". It is owed one run.

## 5 · The file's rule: every problem found gets its action

* §8 lists two found problems with their rows (the slow mode, the stop's reach). **B2:** the return is a third: on
  today's default a return to a seen frame, read from the device's cache in every arm by the page's own derivation
  (§5), waits 888 ms against 544 to 558 ms in the K arms (−330 to −344 ms, past N2's 18 ms gap), and the page says
  "not diagnosed" with no action. `queue-measure-2026-12-22.md` §Rules: "Open and noted are not actions." It gets its
  own row (a reader meets it on every default open).

## 6 · Smaller

* **n1.** Round 1's first visit began about 9 s before `7da6f9951` (the *Run* amendment) was pushed; the page's
  decision, outcomes and predictions were pushed 17 minutes earlier at `c767208e5`, and the amendment only states the
  pinning the run used. No effect on a number; the page's sentence "before any counted visit" for §4's amendment should
  say "pushed as round 1 began".
* Comment budget: `scripts/comment_budget.sh` ok on the branch. `docs/client/design.md`'s Open line and
  `docs/lines/client.md` hold no row or campaign name. No private name or deployment host in the diff.

## 7 · Verdict

Not ready to merge. The measurement is sound and every number recomputes; the verdict, outcome Z provisional, is the
one the rows support for the arms run. Blockers: **B1** (a candidate culled on a wrong derivation, owed one run) and
**B2** (a reader's wait found without an action). Minor: m1 to m3, n1. Fix rows appended to
`queue-measure-2026-12-22.md`: **KEEP-AHEAD-DEPTH-FIX** (the page corrected for m1 to m3 and n1; the one-way K arm run
once, pre-registered) with its review, and **RETURN-SEEN-WAIT** (where a return to a seen frame's 0.9 s goes on the
default, and the smallest fix behind its test) with its review.
