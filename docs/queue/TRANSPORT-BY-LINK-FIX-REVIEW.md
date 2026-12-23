state: done
started: 2026-12-23 04:25 UTC
heartbeat: 2026-12-23 04:28 UTC
by: HaQBBgHi
outputs: claude/transport-by-link 14e859023, PR 697; findings on claude/work-ledger

## Plan
Decides: whether PR 697 at the fix's commit (c2f93d317) is ready to merge into `claude/fast-link-run`.
1. Read the findings (B1, M1, m1-m4, n1, n2) and the diff 2c04503b3..c2f93d317; check each closed as worded.
2. ENT's numbers and limits against `stacks.md` §6.1 verbatim; quinn and kernel quotes against their sources where reachable.
3. M1's race recomputed from §2's rows (derived).
4. The owner's misleading-cases table: present? If not, write it on the fix's branch, theory only.
5. Nothing else changed: the diff's paths; check_links no new unresolved path; line-doc size on the merged scratch tree.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-23 04:28 UTC: 2026-12-23 04:50 UTC: B1, M1, m1-m4, n1, n2 checked closed; the misleading-cases table was missing, written on claude/transport-by-link 14e859023 (theory), line doc trimmed to 12 255 bytes. Next: findings file, then done.
2026-12-23 04:25 UTC: claimed. Next: the brief.

## Result

Done: blind review of PR 697 at the fix's `c2f93d317`; findings `docs/queue/TRANSPORT-BY-LINK-FIX-REVIEW/findings.md`. No blocker.
Closed as worded: B1 (ENT in §2 with stacks.md's numbers and limits, re-read verbatim: 0.842, 0.847, 42 of 64, five paired rounds, 176 s against ~9.6 s, "not of a radio"; every "only"/"once" and rule D corrected in place; quinn-proto 0.11.19's thresholds and loss test verbatim from the crate, the server sets neither), M1 (the race's numbers recomputed, derived), m1-m4, n1, n2.
Nothing else changed: the diff is the page, T6, the line's row; check_links the same 3 old unresolved paths; the branch's base is `claude/fast-link-run`'s tip.
Written by this review, at the brief's word: the owner's table of the cases where the link's type misleads was missing; added to §4, theory only, judgements labelled (`14e859023`); the line doc, over the gate's 12 288 bytes, trimmed to 12 255 in the same commit.
n3 (a wording minor for the gathering row): quinn's Cubic cuts at most once a round trip, not at each reordered packet.
Ready to merge: claude/transport-by-link, 14e859023 (into claude/fast-link-run; not merged here).
Fixtures: as the page's; theory, no run; the new table has had no reader but its writer.
In plain words: the fix did what its review asked, and its numbers and quotes check out. The table of networks that fool a link-type rule was missing, so this review wrote it: in each case what matters is the path (loss, blocked UDP, a change of address), which the type does not show. The answer stays: no rule by link.
