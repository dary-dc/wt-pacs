state: done
started: 2026-12-21 18:36 UTC
heartbeat: 2026-12-21 18:40 UTC
by: fDHrq9vx
outputs: findings: claude/work-ledger docs/queue/SPLIT-RUN-PROTOCOL-FIX-REVIEW/findings.md (2dec3d5d9); PR 576 reviewed, not merged

## Plan

Decided: a blind review of §7 of `docs/transport/evidence/network-change.md` on `claude/network-change-theory` at `363ae8df5`
(PR 576), against `docs/queue/SPLIT-RUN-PROTOCOL-REVIEW/findings.md`; nothing merged, built or run. (1) Each finding B1-B3,
M1-M2, m1-m6, n1-n2: closed, partly, or not, read in §7's text (not the fix's walk). (2) §6 unchanged (diff), and each
refutation still §6's. (3) CLAUDE.md §Measurement point by point again. (4) Each arm loses only on its merits: new text
checked for new bias (offset list, Williams square by script, noise rule arithmetic, three-arm form). Severity as the
review's. Blockers append -FIX-2 and -FIX-2-REVIEW rows. Note: the fix's status file was read at claim (ledger.py prints
none of it; read before §7 by the worker), so the read is blind to its walk only in that the findings are re-derived from §7.

## Resume

2026-12-21 18:39 UTC: findings pushed (no blocker; M1 Wi-Fi back anchors; m1-m2, n1-n2); next: ledger.py done
2026-12-21 18:36 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: blind review of network-change.md §7 at `363ae8df5` (claude/network-change-theory, PR 576), not merged. Findings: `docs/queue/SPLIT-RUN-PROTOCOL-FIX-REVIEW/findings.md`.
Closed: B1 (lab host origin, C9; the read is `cache: "no-store"`), B2 (the 12 offsets rerun from the seed: identical), B3 at Wi-Fi lost, M1, M2 (Williams checked by script, five and three arms), m1-m6, n1-n2. §6 unchanged; each refutation still §6's.
No blocker; no fix rows appended.
M1 (major): Wi-Fi back has no anchors (`t_end`, `t_change`, the void window, "early" are written for Wi-Fi lost), yet 3 is scored there; define `t_on`, `t_default`, window and early before any round.
m1: `T` and C9 need `fetch-done`/`fetch-failed`, posted only by PR 590's observe.js, not PR 583's; m2: dials started by `online` uncounted. n1: Williams holds within rounds only; n2: `a` is read from rows, not set exactly.
Line doc left to the next row that edits §7 (no branch of this row's own). Gate not run: documents only.
For the owner, in plain words: the fix closes everything the first review found; one gap matters, the timing marks for when Wi-Fi comes back (where "connect over Wi-Fi before letting go of mobile" is scored) are not written down, and should be before the phone evening so the answer cannot be shaped afterwards.
