state: done
started: 2026-12-07 10:10 UTC
heartbeat: 2026-12-07 10:12 UTC
by: UzT585af
outputs: findings in this file (no blocker; r1, r2 minor). No PR, no row appended; nothing merged, moved, tagged or deleted.
## Resume
Done 2026-12-07 10:12 UTC. Nothing to resume. Next: the owner's three choices on docs/queue/DISCARDED-RECORD.md, with r1 and r2's two corrections
applied in place by whoever next touches that file (no fix row: neither changes the proposal or a choice).
## What was reviewed
`docs/queue/DISCARDED-RECORD.md` and the line in `docs/lines/coordination.md` §Open 4 as changed by `b803f1a96`
(DISCARDED-RECORD-FIX, session token Mzy4A6ot), diffed against `1ac9cadfb` (the reviewed text); this session wrote neither the
row (xbadoLQe), its review (6JM96bAV) nor the fix. Sources re-read on origin at 10:12 UTC: `main` `ab2cc0fb0`, `claude/work-ledger`
`193e8994d`, the branch tips named. Fixtures and their limits: a reading and git-query review, nothing run or timed; containment by
`git merge-base --is-ancestor` and `git branch -r --contains` at branch tips only; table counts by a small parser over
`docs/lines/{codecs,client}.md` on the work ledger (rows that start with `|`, separator lines dropped, first row of each table
taken as its header).

## Each finding, closed or not (*measured* by git or read at the source)
* **B1 closed.** The eight added rows read at their sources on `main`: `docs/client/design.md` lines 80 ("the residual dropped"), 93
  ("resilience parked"), 102 (native paused, *reaffirmed 2026-12-01*), 105 (no second picture above 8 bits), 106 (the content crop);
  `docs/design/client.md` line 80 (a separate paint worker, not built); `docs/design/wire.md` lines 116-121 (PR 473, not merged by its
  rule) and 122, 201 (the server choosing the order, rejected). The fix's correction of the review holds: `docs/design/delivery.md` has
  184 lines and neither sentence; they are `wire.md`'s. Tips and containment: `mobile-decode` `0dcb3baf9` (58 files, +7 651; 14 docs,
  44 lab), `revisit-cost` `621130bb0`, `release-asks-first` `83d56fb8c` (55 files, +1 907, `server/src` 8 files) are each in neither
  `main` nor any other remote branch; `native-notes` is in `main`. §1 holds 25 rows (17 + 8).
* **m1 closed.** Per table, re-run: `codecs.md` 12 + 7 rows, branch links 5 + 2, queue links 16 + 3; `client.md` 12 + 11, 6 + 0, 16 + 8;
  whole files 22 + 27 queue links; 0 commit permalinks. Every figure in the fix matches.
* **m2 closed.** `git ls-remote --tags origin` without peeled lines: 40.
* **m3 closed.** P3 and Result 3 read "`main` (or a branch `main` contains)".
* **m4 closed.** `docs/av1/README.md` exists on `main`; `docs/codecs/` holds a `README.md` and no `design.md`.
* **n1 closed**: one sentence in P3 names the three proposed removals.
* **Nothing else changed**: the diff touches only §Corrected (new), §Fixtures, §1's table and findings, P1's home, P3, the cost, the
  Result and the owner's paragraph; P2, §2 and the recommendation are untouched.

## Findings (new, minor; no blocker)
**r1: the count says ten, the list names eleven.** Finding (a) enumerates: the element for DBT and US B (2), the colour view (3),
the fixed slots (4), a first picture by the link, R by geometry and S's §12 (7), decoded frames handed back (8), the second picture
above 8 bits and the content crop (10), asks above the fill (11). The owner's paragraph lists the same eleven under "Ten set-aside
ideas". With `frame-copy`'s two, thirteen on eight branches, not twelve. The same "ten" is in Result 2, the fix's status file and
`coordination.md` §Open 4. Correction: "eleven ... seven branches (thirteen on eight with `frame-copy`)".
**r2: P3's tag count applies its rule unevenly, and one reason is wrong.** P3 says (a) for lab-only or small code, (b), a tag, otherwise.
The fix tags `revisit-cost` because its diff "touch[es] `server/` or `client/`": against `main` it does (92 files), but its base
`1d02a7188` is not in `main`; from its merge base with `claude/release-2026-12-07` its own changes are 3 docs and 25 lab files.
Under the same rule `colour-view` (11 lab files), `preview-vs-preview` (docs and lab) and `us-element` (lab, docs, 3 `ingest`, 1 script)
are lab-and-docs like `mobile-decode`, which the fix sends by (a). By the stated rule the tags today are two (`frame-ring`: 15
`client/` files; `release-asks-first`: `server/src`), plus `us-element` if its element player counts as "code that will never run" as
P3's own example says: three, four with `frame-copy`. Either the count becomes three (four), or P3 states a size bar that makes it six.
Neither changes the recommendation or the owner's three choices; both change a number the owner reads.

## Result
1. B1, m1-m4 and n1 closed against their sources; the fix's correction of the review (`wire.md`, not `delivery.md`) holds.
2. Two minor errors the fix introduced or carried: the candidate count is eleven on seven branches, not ten (r1); the tag count of six
   does not follow P3's own rule, and `revisit-cost`'s reason is its base, not its work (r2: three by the rule, four with `frame-copy`).
3. No blocker, so no fix row: the corrections are two numbers and one clause, given above.
Fixture limits: git queries at branch tips; table counts by parser; the decision pages as searched by the fix, not re-searched.

For the owner, in plain words: the corrected proposal now lists what its sources hold, and every count it gives was re-checked and
holds, with two exceptions that do not change anything you are asked to choose. It says ten set-aside ideas live only on unmerged
branches but lists eleven; and it says keeping their code would take six tags, but by its own rule (tag only real product code that
will never run, merge the rest as lab and docs) it is three, four if this week's release does not land. The proposal and your three
choices are the same as before: where the "Set aside" table lives, the code rule, and whether this settles the archive policy.
