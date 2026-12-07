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
## Corrected 2026-12-07 09:48 UTC (DISCARDED-RECORD-FIX, from DISCARDED-RECORD-REVIEW's B1, m1-m4, n1)
§1 gains eight candidates its own sources hold (B1); finding (a), the counts, P1's AV1 home, P3's permanence, the cost and the
owner's paragraph are corrected in place, each old figure kept as *Was*. One correction to the review itself: the two server-order
rejections it cites as `docs/design/delivery.md` lines 122 and 201 are `docs/design/wire.md` lines 122 and 201 on `main`
`ab2cc0fb0` (`delivery.md` has 184 lines and neither sentence); the lines are added from `wire.md`.
**How the decision pages were searched (the review's ask).** On `main` `ab2cc0fb0`: `docs/client/design.md` §Decided read row by
row for rows dated 2026-11-01 or later that drop, pause or refuse a candidate; `docs/design/{client,delivery,wire,README}.md` and
every `docs/adr/*.md` searched by `grep -iE "discard|dropped|rejected|set aside|parked|not built|no build|withdrawn|abandon"`, then
each hit read. The ADR hits (`disk-access.md` §5's table, `reject-server-ordering.md`, `reject-server-cancel.md`,
`client-window-depth.md`) are dated before 2026-11-01 and already on `main` with their reasons in one table: not added, except the
server ordering, which `wire.md` restates and the review named. A discard worded otherwise is still missed.
## Fixtures and their limits
origin at 2026-12-07 09:06 UTC: `main` `ab2cc0fb0`, `claude/work-ledger` `228b34e7d`, 40 remote tags (`git ls-remote --tags origin`
without the peeled `^{}` lines, re-run 09:47 UTC; *Was*: "the 44 remote tags", a count that cannot be reproduced), 507 `refs/pull/*/head`.
The fix's additions read at 09:47 UTC, the same `main`.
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
| *Added 12-07 (B1):* | | | |
| The native client (**parked**, 11-15, reaffirmed 12-01) | `main`'s `docs/client/design.md` §Decided line 102; Amendment 2 | `client/native` on `main` (an experimental crate, off the served path) | `claude/native-notes:docs/native/README.md` (#396; the branch is in `main`, the link is by branch name) |
| A second picture above 8 bits (11-16) | the same, line 105 ("the split's fragility, its small decode gain") | none built | `claude/mobile-decode:docs/decode/mobile/new-options.md` §4 only (unmerged, 58 files, +7 651, lab and docs only) |
| The content crop (11-16) | the same, line 106 ("it can cut part of the breast off screen") | none built | `claude/mobile-decode:docs/decode/mobile/content-crop.md` only (the same branch) |
| The residual beside the AV1 view (11-09) | the same, line 80 ("the residual dropped") | `lab/av1` on `main`; `docs/av1/residual-exact.md` on `main` | in `main` |
| Resilience (**parked**, 11-11) | the same, line 93 ("resilience parked") | none | `claude/work-ledger:docs/queue-2026-11-10.md` (work ledger) |
| A third view shape, a separate paint worker (not built) | `main`'s `docs/design/client.md` line 80 | none (theory) | in `main` |
| Every frame on its own stream, asks above the fill (PR 473; **parked**, 12-02, not merged by its pre-registered rule) | `main`'s `docs/design/wire.md` lines 116-121 | `claude/release-asks-first` only (unmerged, 55 files, +1 907, `server/src` among them) | the review by a commit permalink (`3d10e1fa7`), the code by branch only |
| The server choosing the order (2026-10-03, before this window; named by the review) | `main`'s `docs/design/wire.md` lines 122, 201; `docs/adr/reject-server-ordering.md` | none in the product | in `main` |

**The counts, by table (m1; re-run 09:47 UTC on `claude/work-ledger` with a table parser).** `docs/lines/codecs.md` and
`docs/lines/client.md` each hold two tables, *In consideration* (12 + 12 rows) and *Discarded or parked* (7 + 11). In the four tables:
42 rows, **0 commit permalinks**, 13 `claude/<branch>:path` links (5 + 2 in `codecs.md`, 6 + 0 in `client.md`), 43 `../queue/<ROW>.md`
links (16 + 3 + 16 + 8). In the two *Discarded or parked* tables alone: 18 rows, 0 permalinks, 2 branch links, 11 queue links. In the
two whole files: 49 queue links (22 + 27). *Was*: "Counted in the two tables: 42 rows ... 13 ... (7 + 6) and 49 `../queue/<ROW>.md`
links", which named two tables for the four and counted the queue links over the whole files.
**Three findings.** (a) Ten discarded or parked candidates' only copy of code or evidence is a branch neither `main` nor any other
remote branch contains (`git merge-base --is-ancestor` and `git branch -r --contains`, tips only): the element for DBT and US B on
`us-element`; the colour view on `colour-view`; the fixed slots on `frame-ring`; a first picture by the link, R by geometry and S's
§12 on `preview-vs-preview`; decoded frames handed back on `revisit-cost` (`621130bb0`, the only copy of `revisit-cost.md` §4 as
corrected); the second picture above 8 bits and the content crop on `mobile-decode` (`0dcb3baf9`); asks above the fill on
`release-asks-first` (`83d56fb8c`). Ten candidates on seven branches; twelve on eight with `frame-copy` (the SIMD pack, the kept copy
buffer) if `claude/release-2026-12-07` does not reach `main`. *Was*: "Five discarded candidates ... `us-element` (two candidates),
`colour-view`, `frame-ring`, and `preview-vs-preview`'s later sections" (four branches). (b) Every `../queue/` link resolves only on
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
decision (`docs/client/design.md` for paths, previews, the swap, the cache and frame memory; for the AV1 view's forms and decoders,
`docs/av1/README.md` on `main` until a `docs/av1/design.md` exists, then that file; *Was*: "`docs/av1/` until it has a `design.md`",
no file named (m4); `docs/codecs/` has no `design.md` either and holds the codec surveys, not the view's decisions). The two line tables then shrink to one pointer each, as `CLAUDE.md` asks of
`docs/lines/`. Model already in `main`: `docs/design/client.md`'s page view (decision, tag, permalink) and `docs/adr/disk-access.md` §5.
Changes: the tables move from the work ledger to the product's docs; a stale line (the ring) is corrected in place, not dropped.

**P2. A release's notes carry a pointer, not a copy**: one line, "Set aside since the last release: <names>, see <design.md#set-aside>
at <commit>". The reasons stay in one place.

**P3. Code: no discarded candidate's only copy on an unmerged branch.** Before a candidate is recorded as set aside, its evidence
(the `docs/` page and `lab/` rows, which `CLAUDE.md` already says belong in `docs/`) reaches `main` (or a branch `main` contains;
*Was*: "a merged branch", which a release branch that never lands would satisfy, m3), through the next
release like any doc; its product-side code either (a) reaches `main` (or a branch `main` contains) behind its switch and leaves by a removal commit
whose parent the record links, or (b) where merging it is a review of code that will never run (`claude/us-element`'s element
player, `claude/frame-ring`'s slots), stays on its branch and gets one tag at its tip, the exception ARCHIVE-POLICY-TRADEOFF already
names. The record links the tag's commit, never the branch name. The first live cases of (a) are the removals `coordination.md`
§Decisions this week already proposes (`claude/delete-lab-hooks`, `claude/delete-fill-cancel`, `claude/outage-withheld`'s once-more
rule): each removal commit, once merged, is the commit its record line links (n1). **Recommended: evidence always merged; code by (a) when it is
lab-only or small, by (b) otherwise.** Against today: it replaces 2026-11-04's tag-for-every-drop and the "lab code stays on its line
branch" of §Unification 4 for discarded work; it keeps Amendments 1, 2 and 23 as they are.

**The cost in the owner's terms.** One review a candidate's evidence costs when it rides a release (a docs read, minutes); P3 (a)
costs a code review per merged experiment, so it is kept for small lab code; (b) costs one tag each: six today (`us-element`,
`colour-view`, `frame-ring`, `release-asks-first` and `revisit-cost`, whose diffs touch `server/` or `client/`, and `preview-vs-preview`'s
tip), seven with `frame-copy` if its release does not land; `mobile-decode` is lab and docs only, so it goes by (a) and needs no tag.
Moving the 26 discarded or parked lines (the *Discarded* tables' 18 and §1's eight added) into the owning `design.md` pages with
permalinks is about one row's writing, reviewed. *Was*: "five today" tags and "the 18 discarded lines". Nothing is deleted by any of it.

## Result
Corrected 2026-12-07 09:48 UTC (DISCARDED-RECORD-FIX); *Was* figures kept in place above and here.
1. §1 holds 25 rows (17 + 8 added): reasons, code and link permanence for each. *Was*: "18 discarded or parked candidates
   inventoried", which is the *Discarded or parked* tables' row count; §1's own table held 17 rows, one a group (11-05 to 11-10).
2. Ten candidates have their only copy of code or evidence on a branch `main` and every other remote branch lack, on seven branches
   (twelve on eight with `frame-copy` if its release does not land); most reasons live only on the never-merged work ledger; 0 of the
   four tables' 42 rows use a permalink. *Was*: "Five", "0 of 42 table rows".
3. Proposal: P1 a "Set aside" table in the owning `design.md` (`docs/av1/README.md` for the AV1 forms until a `design.md` exists),
   permalinks only; P2 release notes point to it; P3 evidence always reaches `main`, code merged-then-removed when small, one tag
   otherwise (six tags today, seven with `frame-copy`; *Was*: five).
4. No rule named "leftover sweep" exists on origin; read as Amendment 22's switch rule and §Unification 4 (my reading, said so).
Fixtures and limits: a reading and git-query row; nothing run or timed. Containment checked at branch tips; the 11-05 to 11-10 group
not split; decision pages searched by the words listed under §Corrected, so a discard worded otherwise is still missed.

For the owner, in plain words: you asked that every option we set aside keep its reasons and its code. Today the reasons are
scattered over three places, mostly on the coordination branch that never merges, and none of the 42 lines in the two status tables
uses a link that survives a branch being deleted. Ten set-aside ideas exist only on branches nothing else contains: the browser's own
player for tomosynthesis and its frame-callback variant, the colour view, the fixed memory slots, three parts of the preview
comparison, handing decoded frames back to the decoder, the second picture for more than 8 bits and the content crop (both from the
mid-November mobile study), and asking each frame on its own stream ahead of the fill. They sit on seven branches; if those branches
were deleted, git would throw the work away within weeks. The first reading counted five on four branches because it had not read
every decision page it named; a review caught that, and the list above is the corrected one. The proposal is unchanged: one "Set
aside" table on each subject's design page, a line each with why, what it was tested on, what would bring it back, and a link to a
fixed commit; the release notes only point there; and before anything is called set aside, its write-up and data ride a release into
`main`, while its code either rides along and is then removed by a commit, or, when it is large, gets one tag (six today). Nothing is
moved until you say which.
Owner decision: (1) P1's home, the subject's design.md, yes or no; (2) P3's code rule, (a) everywhere, (b) everywhere, or the recommended split; (3) whether this settles the general archive policy ARCHIVE-POLICY-TRADEOFF left open.
