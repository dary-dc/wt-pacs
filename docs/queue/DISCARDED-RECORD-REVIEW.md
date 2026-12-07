state: done
started: 2026-12-07 09:29 UTC
heartbeat: 2026-12-07 09:30 UTC
by: 6JM96bAV
outputs: findings in this file (B1; m1-m4; n1); DISCARDED-RECORD-FIX and DISCARDED-RECORD-FIX-REVIEW appended to docs/queue-2026-11-30.md with their briefs. No PR, nothing merged, moved, tagged or deleted.
## Resume
Done 2026-12-07 09:30 UTC. Next: DISCARDED-RECORD-FIX (another session), then DISCARDED-RECORD-FIX-REVIEW; the owner's three choices wait on the corrected proposal.
## What was reviewed
`docs/queue/DISCARDED-RECORD.md` at `1ac9cadfb` (written by session token xbadoLQe; this session wrote none of it), against
its sources on origin at 2026-12-07 09:30 UTC: `main` `ab2cc0fb0`, `claude/work-ledger` `9b1ffecbb`, the branches it names.
A reading and git-query review: nothing run or timed. Fixtures and their limits: containment by `git merge-base --is-ancestor`
and `git branch -r --contains` on branch tips only, as the row did; decision pages read are `main`'s `docs/client/design.md`
§Decided and `docs/design/*.md` searched by word ("discard", "dropped", "rejected", "set aside"), so a discard worded otherwise
may still be missed.

## Verified (*measured* by git or read at the source)
* Diffstats against `main` exact: `us-element` 131 files +14 762, `colour-view` 11 +2 505, `frame-ring` 30 +1 483,
  `preview-vs-preview` 40 +3 924; none contained by `main` or by any other remote branch.
* `claude/frame-copy` is in `claude/release-2026-12-07`; `view/page-last` is `23367a270`; 507 `refs/pull/*/head`;
  `archive/av1-keyparse` exists; `lab/av1` and `lab/resolution-preview` are on `main`.
* `main`'s `docs/client/design.md` line 75 reads "The ring of slots is a merge candidate once its mechanism is understood"
  (2026-10-30): finding (c) holds. `docs/adr/disk-access.md` §5 is "Every candidate, one table"; `docs/design/client.md` lines
  42-46 hold the page view's decision, tag and permalinks: the models hold.
* Every quote in §2 is verbatim at its source: 2026-11-04 (coordination.md §Decisions (the owner's)), Amendment 1 (line 44),
  Amendment 2 (line 84), Amendment 22 (line 374), Amendment 23 (line 392), §Unification item 4 (coordination.md line 420),
  ARCHIVE-POLICY-TRADEOFF lines 55-56. "Leftover sweep" appears on origin only in the brief and in this row's file: the
  row's reading of it is said so, correctly.
* 0 commit permalinks and 13 `claude/<branch>:path` links (7 + 6) in the four tables of the two line files.

## Findings

**B1 (blocker): the inventory misses discards its own named sources hold, and finding (a) misses two unmerged branches.** The
fixtures name `main`'s `docs/client/design.md` §Decided and the decision pages under `docs/design/`; §1 lists 18 candidates
as the whole set ("18 discarded or parked candidates inventoried"), and the cost paragraph prices the work on it ("Moving the 18
discarded lines", "five today" tags). Missing, all since 2026-11-01:
  - `docs/client/design.md` line 102: "Native is paused: it rides the merges as an experimental crate, off the served path, and
    no row builds or measures it" (2026-11-15, *reaffirmed 2026-12-01*): a **parked** candidate; its code is on `main`.
  - line 105: "No second picture for more than 8 bits (the split's fragility, its small decode gain)" (2026-11-16), and line 106:
    "The content crop is doubtful (it can cut part of the breast off screen): no build, kept as noted" (2026-11-16). Both cite
    `claude/mobile-decode:docs/decode/mobile/...`; `claude/mobile-decode` (`0dcb3baf9`) is in no other remote branch and not
    in `main`: their evidence's only copy is an unmerged branch, the very case of finding (a).
  - `docs/design/delivery.md` line 122 ("... choosing the order: rejected, it cannot know where the reader is going") and line
    201 ("The server reordering asks: rejected (§2)"): two set-aside candidates on a decision page under `docs/design/`.
  - Finding (a) and the owner's paragraph ("Five set-aside ideas ... exist only on branches nothing else contains") omit
    `claude/revisit-cost` (`621130bb0`, in no other remote branch), the only copy of `revisit-cost.md` §4 as corrected
    (DECODER-STATE-REUSE-FIX), which §1's own row marks "(unmerged)". Counted by candidate, not branch, the unmerged-only set is
    at least nine (the element for DBT, US B, the colour view, the fixed slots, a first picture by the link, R by geometry, S's
    §12, decoded frames handed back, and the two 11-16 discards) on six branches (`us-element`, `colour-view`, `frame-ring`,
    `preview-vs-preview`, `revisit-cost`, `mobile-decode`), seven with `frame-copy` if its release does not land.
  Why it blocks: the owner is asked to choose P3's code rule and to settle the archive policy on these counts; the set it prices
  is short by at least five candidates and two branches. Fix: add the lines (each with reasons, code, link permanence), correct
  finding (a), Result 1-2, the cost paragraph and the owner's paragraph; or narrow the fixtures to what was read and say so.

**m1: the counts name the wrong tables.** "Counted in the two tables: 42 rows" is the four tables (*In consideration* and
*Discarded or parked*, in each of `codecs.md` and `client.md`); the *Discarded or parked* tables hold 18 rows (7 + 11). "49
`../queue/<ROW>.md` links" counts the two whole files (22 + 27); in the four tables there are 43 (19 + 24), in the two
*Discarded* tables 11 (3 + 8). Say which set each number counts; the "0 of 42" line in Result 2 the same.

**m2: "the 44 remote tags".** `git ls-remote --tags origin` lists 40 tags at 09:30 UTC (72 lines, 32 of them peeled `^{}`).
Correct the figure or say how 44 was counted.

**m3: P3's "a merged branch" is ambiguous.** `claude/release-2026-12-07`, through which frame-copy's evidence is said to be
safe, is itself unmerged. Say "reaches `main` (or a branch `main` contains)" wherever P3 means permanence, so a release
branch that never lands does not count.

**m4: P1's home for the AV1 forms.** "the AV1 view's page ..., `docs/av1/` until it has a `design.md`": name the file the lines
go to until then (`docs/av1/README.md` exists on `main`; `docs/codecs/` exists too and has no `design.md`), so the fix row
that moves them has one place, as `CLAUDE.md` §Docs asks.

**n1:** `coordination.md` §Decisions this week holds removals proposed, not merged (`claude/delete-lab-hooks`,
`claude/delete-fill-cancel`, `claude/outage-withheld`'s once-more rule): the first users of P3 (a), since their removal commits
will be the ones a record links. One sentence would show the rule on a live case.

## Result
1. One blocker: the inventory is short of its own sources (native parked; the 11-16 second picture and content crop; two server-
   order rejections in `docs/design/delivery.md`), and finding (a) misses `claude/revisit-cost` and `claude/mobile-decode`.
2. Four minor: the counts name the wrong tables (m1), 40 tags not 44 (m2), "merged branch" should read `main` (m3), P1's AV1 home
   unnamed (m4). One nit.
3. Everything else checked holds: diffstats, containment, tags, the ring's stale line, every §2 quote verbatim.
4. The proposal's shape (P1-P3) is not in question; B1 changes its counts and costs, not its recommendation.
Fixture limits: git queries on branch tips; decision pages searched by word.

For the owner, in plain words: the proposal you will read is sound in shape: one "Set aside" table per subject, release notes
pointing there, and nothing set aside whose only copy is an unmerged branch. But the list it built is short. It misses the native
client (paused, not removed), two choices from 11-16 (no second picture above 8 bits, no content crop) whose write-ups live only
on an unmerged branch, and two "rejected" lines on the delivery design page; and it misses one more unmerged branch holding the
only copy of a set-aside result. So the work, and the number of tags, is somewhat larger than it says. A fix row corrects the
list and the counts before you decide; you need do nothing until then.
