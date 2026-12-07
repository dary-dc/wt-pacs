state: done
started: 2026-12-07 09:06 UTC
heartbeat: 2026-12-07 09:09 UTC
by: xbadoLQe
outputs: this file (the proposal, at its §Proposal); one pointer line in docs/lines/coordination.md §Open 4. Nothing moved, merged, tagged or deleted; no PR.
## Resume
Done 2026-12-07 09:09 UTC. Nothing to resume. Next: DISCARDED-RECORD-REVIEW (another session), then the owner's word on §Proposal's three choices.
## Question
Amendment 24 (the owner's ask, via §Resume 2026-12-07): every discarded candidate documented with its reasons, for the releases, and its
code kept in history where it was tried. A proposal only (CLAUDE.md: "Propose before implementing when the change is structural").
## Fixtures and their limits
origin at 2026-12-07 09:06 UTC: `main` `ab2cc0fb0`, `claude/work-ledger` `228b34e7d`, the 44 remote tags, 507 `refs/pull/*/head`.
Inventory = CANDIDATES-STATE's two *Discarded or parked* tables (`docs/lines/codecs.md`, `docs/lines/client.md` on the work ledger,
reviewed and fixed, no blocker), the decision pages on `main` (`docs/client/design.md` §Decided, `docs/design/client.md`,
`docs/adr/`), and the status files those tables cite. Containment by `git merge-base --is-ancestor` and `git branch -r --contains`
on the branch tips (not every commit of a branch); the 11-05 to 11-10 discards checked as a group, not one by one; links counted by
pattern in the two tables only (a link in another form is not counted).

## 1. The inventory (*measured* by git, today)

| candidate (discarded or **parked**) | reasons live in | code lives in | evidence links |
| --- | --- | --- | --- |
| AV1 as the exact form | Amendment 24; `codecs.md` §Decisions 2026-11-05 | `lab/av1` on `main` (the lossless trials) | queue file on the work ledger |
| The element for DBT | BROWSER-DRAWN; `element-step.md` §3 | `claude/us-element` only (unmerged, 131 files, +14 762) | `claude/us-element:...` (dies with the branch) |
| US B, each exact frame by its callback | `us-element-exact.md` §4 | `claude/us-element` only | the same |
| The SIMD pack (**parked**) | Amendment 24; coordination.md §Decisions this week | FRAME-COPY's probe, `claude/frame-copy`, in `claude/release-2026-12-07`, not in `main` | status file |
| Decoded frames handed back | DECODER-STATE-REUSE; `revisit-cost.md` §4 | none (no API takes them) | `claude/revisit-cost:...` (unmerged) |
| The colour view as written | COLOUR-VIEW-REVIEW | `claude/colour-view` only (11 files, +2 505) | status file |
| Earlier discards 11-05 to 11-10 | `codecs.md` §State now, §Decisions | `lab/av1` on `main`; key parsing also under tag `archive/av1-keyparse` | in `main` |
| A first picture by the link | PREVIEW-BY-LINK(-FIX); `preview-vs-preview.md` §13 | none (theory) | `claude/preview-vs-preview` (unmerged) |
| R by geometry alone | the same, item 4 | none beyond the model | the same |
| A server-side link probe | coordination.md §Resume 2026-12-07 | none | work ledger |
| The HTJ2K preview for ultrasound | Amendment 24 | none specific | queue file |
| S, a level stretched | `preview-vs-preview.md` §6, §12 | `lab/resolution-preview` on `main`; §12 and later on `claude/preview-vs-preview` only (40 files, +3 924) | partly in `main` |
| The quarter size | `codecs.md` §Decisions 2026-11-06 | `lab/av1` on `main` | in `main` |
| The kept copy buffer (B) | `copying-a-frame-out-of-the-decoder.md`; FRAME-COPY | `claude/frame-copy`, in `claude/release-2026-12-07` (reaches `main` with that release) | `claude/frame-copy:...` |
| The fixed slots | FRAME-RING-REVIEW, FRAME-COPY | `claude/frame-ring` only (30 files, +1 483: the slots, `frame-slots.md`, its rows) | status files |
| The exact path's B | EXACT-PATH-OPTIONS item 1 | none (theory) | status file |
| The page view (12-02) | `docs/design/client.md` on `main` | removed from `main` by PR 466; tag `view/page-last` (`23367a270`) | a commit permalink (the model) |

Counted in the two tables: 42 rows, **0 commit permalinks**, 13 `claude/<branch>:path` links (7 + 6) and 49 `../queue/<ROW>.md` links.
**Three findings.** (a) Five discarded candidates' only copy of code or evidence is a branch no merged branch contains: `us-element`
(two candidates), `colour-view`, `frame-ring`, and `preview-vs-preview`'s later sections. (b) Every `../queue/` link resolves only on
`claude/work-ledger`, which by `coordination.md` "never merges": the reasons of most discards today live only on that branch.
(c) The tables sit in `docs/lines/`, which `CLAUDE.md` reserves for "the work only ... No design, no results", and `main`'s
`docs/client/design.md` §Decided still reads "The ring of slots is a merge candidate" (2026-10-30), so the decision page and the
line disagree on the fixed slots.

## 2. Today's rules, quoted, and what each leaves (*source*: the files named)

* 2026-11-04 (coordination.md §Decisions (the owner's)): "a dropped experiment becomes an `archive/<name>` tag and one index line."
* Amendment 1 (2026-11-30): "we agreed that we won't have any more archive branches. And we simply decided to make them live in the
  history, and if it was something important, point in the documentation to the commit where they existed." The general policy was
  left open; ARCHIVE-POLICY-TRADEOFF recommends "history and a commit pointer by default; a tag only for work never merged, or a named
  rollback point" (the owner's word pending).
* Amendment 2: "the other view is removed by commit, a tag marks its last commit, and the docs point to it."
* Amendment 23: "a removal is a commit, so history keeps every candidate"; every adoption or removal listed in coordination.md
  §Decisions this week.
* The sweep rules (no rule is named "leftover sweep" anywhere on origin; read as these two, *my reading*): Amendment 22, "a switch
  kept only for a measurement moves to `lab/` or is deleted"; §Unification item 4, "experiment flags that no line still uses leave
  `main`; lab code stays on its line branch."

What they leave: each covers code that **reached** `main` (a removal commit keeps it). None covers an experiment that never merged:
"lab code stays on its line branch" keeps it there, and git keeps it only while a ref reaches it (git-gc NOTES, quoted in
ARCHIVE-POLICY-TRADEOFF). GitHub's 507 pull-request refs also reach PR commits today (*observed*, not a guarantee we rely on). And none
says where the reasons go: they are in status files, line tables and decision pages at once.

## Proposal

**P1. One home for the record: the subject's `design.md`, §Decided, a sub-table "Set aside".** One line each: the candidate; why
(one clause, labelled *measured*, *derived*, *theory* or *the owner*); the scope it was judged on (cells, fixtures, engines, phone);
what would reopen it; a **commit permalink** to the evidence. Parked lines say *parked*. The subject is the one that owns the
decision (`docs/client/design.md` for paths, previews, the swap, the cache and frame memory; the AV1 view's page for the forms and
decoders, `docs/av1/` until it has a `design.md`). The two line tables then shrink to one pointer each, as `CLAUDE.md` asks of
`docs/lines/`. Model already in `main`: `docs/design/client.md`'s page view (decision, tag, permalink) and `docs/adr/disk-access.md` §5.
Changes: the tables move from the work ledger to the product's docs; a stale line (the ring) is corrected in place, not dropped.

**P2. A release's notes carry a pointer, not a copy**: one line, "Set aside since the last release: <names>, see <design.md#set-aside>
at <commit>". The reasons stay in one place.

**P3. Code: no discarded candidate's only copy on an unmerged branch.** Before a candidate is recorded as set aside, its evidence
(the `docs/` page and `lab/` rows, which `CLAUDE.md` already says belong in `docs/`) reaches a merged branch, through the next
release like any doc; its product-side code either (a) reaches the merged branch behind its switch and leaves by a removal commit
whose parent the record links, or (b) where merging it is a review of code that will never run (`claude/us-element`'s element
player, `claude/frame-ring`'s slots), stays on its branch and gets one tag at its tip, the exception ARCHIVE-POLICY-TRADEOFF already
names. The record links the tag's commit, never the branch name. **Recommended: evidence always merged; code by (a) when it is
lab-only or small, by (b) otherwise.** Against today: it replaces 2026-11-04's tag-for-every-drop and the "lab code stays on its line
branch" of §Unification 4 for discarded work; it keeps Amendments 1, 2 and 23 as they are.

**The cost in the owner's terms.** One review a candidate's evidence costs when it rides a release (a docs read, minutes); P3 (a)
costs a code review per merged experiment, so it is kept for small lab code; (b) costs one tag each (five today: `us-element`,
`colour-view`, `frame-ring`, `preview-vs-preview`'s tip, and `frame-copy` if the release does not land). Moving the 18 discarded
lines into two `design.md` pages with permalinks is about one row's writing, reviewed. Nothing is deleted by any of it.

## Result
1. 18 discarded or parked candidates inventoried (§1): reasons, code and link permanence for each.
2. Five have their only copy of code or evidence on an unmerged branch; most reasons live only on the never-merged work ledger; 0 of 42 table rows use a permalink.
3. Proposal: P1 a "Set aside" table in the owning `design.md`, permalinks only; P2 release notes point to it; P3 evidence always merged, code merged-then-removed when small, one tag otherwise.
4. No rule named "leftover sweep" exists on origin; read as Amendment 22's switch rule and §Unification 4 (my reading, said so).
Fixtures and limits: a reading and git-query row; nothing run or timed. Containment checked at branch tips; the 11-05 to 11-10 group not split.

For the owner, in plain words: you asked that every option we set aside keep its reasons and its code. Today the reasons are
scattered over three places, mostly on the coordination branch that never merges, and none of the 42 lines uses a link that
survives a branch being deleted. Five set-aside ideas (the browser's own player for tomosynthesis and its frame-callback variant, the
colour view, the fixed memory slots, part of the preview comparison) exist only on branches nothing else contains: if those branches
were deleted, git would throw the work away within weeks. The proposal: one "Set aside" table on each subject's design page, a line
each with why, what it was tested on, what would bring it back, and a link to a fixed commit; the release notes only point there; and
before anything is called set aside, its write-up and data ride a release into `main`, while its code either rides along and is then
removed by a commit, or, when it is large, gets one tag. Nothing is moved until you say which.
Owner decision: (1) P1's home, the subject's design.md, yes or no; (2) P3's code rule, (a) everywhere, (b) everywhere, or the recommended split; (3) whether this settles the general archive policy ARCHIVE-POLICY-TRADEOFF left open.
