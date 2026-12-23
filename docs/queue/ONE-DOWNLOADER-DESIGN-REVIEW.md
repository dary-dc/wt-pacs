state: done
started: 2026-12-23 16:40 UTC
heartbeat: 2026-12-23 16:45 UTC
by: D4roNEhC
outputs: claude/work-ledger bd6aa16e5 (findings; fix rows appended); reviewed claude/one-downloader-design 91acf7e21, PR 761, not merged

## Plan

Decided: whether `docs/client/evidence/one-downloader-design.md` (claude/one-downloader-design 91acf7e21, PR 761) answers
the brief of ONE-DOWNLOADER-DESIGN and is right; nothing built or run. In order:
1. Each "why" claim checked against the code at d9e6158a4 by the file and line it cites.
2. Each candidate's count (lines, files, message kinds, state, workers, sessions, decoders, tests) recounted from the code;
   added lines labelled estimate; a candidate that adds more than it removes says so first.
3. Bytes (x sent for each byte needed), J1's wait band and the disk figure rederived from their stated inputs.
4. The simpler form looked for: a candidate the page missed or dismissed without a reason.
5. The migration steps: the release works after each.
6. Nothing outside the brief changed (diff against the base); link check and line-doc size on a scratch merge.
Ends "ready to merge: branch, commit", or blockers with their fix row and its review appended to the queue file.

## Resume

2026-12-23 16:41 UTC: Reading page 91acf7e21 against code at d9e6158a4 (plan pushed 448e5b13f). Next: check cited lines, recount, findings in docs/queue/ONE-DOWNLOADER-DESIGN-REVIEW/findings.md.
2026-12-23 16:40 UTC: claimed. Next: the brief.

## Result

Blind review of `docs/client/evidence/one-downloader-design.md` on `claude/one-downloader-design` at `91acf7e21` (PR 761). Nothing was built or run. Every finding was read from the code at `d9e6158a4`, or derived from it: `docs/queue/ONE-DOWNLOADER-DESIGN-REVIEW/findings.md`.
* Checked and right: every line §1 cites; the level-series precedent; the side path leaving the session's fill alone; §3's sums (−4, +17, 21); every ratio in §4 recomputed (2.99-3.18×, 3.98×, 1.22×, disk 1.82×); the gate's line-doc size and link checks (3 links unresolved, all older than this change).
* B1 (blocker): one bundle drops E's fill cap. WIRE's `{}` or an absent `to` means "the last frame", which is 2N−1 in one bundle. A whole-series fill therefore also sends the exact frames: 5.6× sent for each byte needed on `dbts_b1` (derived). §5 step 1's "nothing changes" holds only for clients that name both ends of a fill, which today's browser and native clients do.
* m1-m8 (minors): the pause's +72 counts as +68 −4; the controller is left out of the count; one shared 256 MiB memory cache; 1.00× against 1.22× in §4; WIRE's envelope rule; the cwnd-follows lab lever; pooling not weighed; the line doc dropped "trial owed".
* Not merged, as the brief says. ONE-DOWNLOADER-DESIGN-FIX and its review are appended to `docs/queue-measure-2026-12-22.md`. No line doc changed: this row has no output branch, and the doc under review is the fix's (m8).
* Fixtures and limits: code read only, at `d9e6158a4`. The times come from the `dbts_b1` rows of one container, as the page cites them. The pooling candidate's browser support was not checked.
For the owner: the design is sound and simpler at run time. It needs one more server rule: a fill that does not name its end must stop at the view's last frame. Without that rule, a client asking "everything" would also download every lossless frame, about 5.6 times the bytes it needs. The rule costs about two lines, and the fix row adds it to the page.
