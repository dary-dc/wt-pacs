state: done
started: 2027-01-02 12:39 UTC
heartbeat: 2027-01-02 12:48 UTC
by: vhrGuoVz
outputs: claude/work-ledger docs/queue/LARGE-SERIES-MAP-REVIEW/findings.md; LARGE-SERIES-MAP-FIX appended

## Plan

Decided by the queue (§Rows, `queue-measure-2026-12-22.md` §Reviews): blind review of `docs/queue/LARGE-SERIES-MAP/page.md`; reading and arithmetic only; nothing merged.
1. Every `path:line` re-read at the commits the page names (`claude/release-v0` `c03da8432a`, `claude/ordered-list-only` `eb9e5198e4`): the line says what the page says.
2. Every number recomputed from its inputs (shapes, window, fill times, store sizes); every source quote checked verbatim where reachable, else named unchecked.
3. The one measured figure (`wantOrder` 173 ms / 4.2 s) rerun as a function in Node, same n.
4. Labels: theory / derived / measured as the page gives them; the brief's four parts all answered.
5. The breaks it found: is each real, and is LARGE-SERIES-VIEW-FIX's brief the simplest form; is anything clearly missed.
Output `docs/queue/LARGE-SERIES-MAP-REVIEW/findings.md`. Ends "holds" (minors listed) or with fix rows and their reviews appended to the queue file, and their review added to LARGE-SERIES-RUN's needs (queue-list head).

## Resume

2027-01-02 12:47 UTC: code lines, arithmetic, wantOrder rerun and three sources checked; the list's size at a jump found over the cap at F 1 GB; next: findings.md, then the fix row
2027-01-02 12:47 UTC: code lines, arithmetic, wantOrder rerun and three sources checked; the list's size at a jump found over the cap at F 1 GB; next: findings.md, then the fix row
2027-01-02 12:39 UTC: claimed. Next: the brief.

## Result

Done: `docs/queue/LARGE-SERIES-MAP-REVIEW/findings.md` on the ledger, blind; read at `c03da8432a` and `eb9e5198e4`, no build.
Holds but for one blocker: every code line re-read, the arithmetic recomputed, three sources checked verbatim (MDN quotas, PMC11440199, PMC6236926; the rest named unchecked).
Measured (Node, 4-core container, a function only): `wantOrder` quadratic with a direction, 5.8–11.9 s at 200k; with read indices the same order frame for frame at the no-direction cost: LARGE-SERIES-VIEW-FIX's form confirmed.
B1 (derived, by the product's `wantOrder` and `ranges`): on `claude/ordered-list-only` a jump has no direction, the still order is one range a frame, so the list passes the 64 KiB cap at a window of ~4,100–4,700 frames: F from 1 GB on its first jump (115 KB at 90k frames), not only near 8k on a directed scroll.
Minors m1–m5: 370k's step ~14 s not ~5 s; the decode scaling's reference frame (mammogram gives 3.9 s at 4×, under the deadline); g = 1 for the empty want; `format.rs:73-78` and `as u32` before the check; copies per part.
Actions: LARGE-SERIES-MAP-FIX and its review appended; the review added to LARGE-SERIES-RUN's needs. The list's mechanism stays for LARGE-SERIES-PLAN.
Fixtures and limits: none run; two scripts beside the findings; no viewer, no phone. No line doc: no output branch.
For the owner: the map is sound; a jump into a long series of small frames fails on the list's branch, earlier than the map said.
