state: done
started: 2026-12-23 04:28 UTC
heartbeat: 2026-12-23 04:34 UTC
by: Ysf9jaPb
outputs: claude/work-ledger da326e45b, docs/queue/FRAMES-OVER-HTTP3-DESIGN-REVIEW/review.md; not ready to merge (B1)

## Plan

Decides: whether PR 701's page (`docs/transport/evidence/frames-over-http3.md` at `90f7cf3ba`) holds as written, i.e. ready to merge or fix rows.
1. Advocate for (a), WebTransport alone with the WebSocket fallback: a subagent that reads the sources the brief names but not the page's Results or Verdict writes (a)'s best case first (re-dial cost, resume-by-ask, planner fixes), pushed to `docs/queue/FRAMES-OVER-HTTP3-DESIGN-REVIEW/advocate.md`.
2. Pre-registration: `e8aec4745` (page) precedes `dbdc319c5` (workflow) and run 51221367734; the rule in the page at `e8aec4745` is the one read; any post-run reading labelled derived.
3. Rows: the artifact committed under `docs/transport/evidence/frames-over-http3/2026-12-23/`; counts (10/10, 20/20, 5/10, 18/20) recomputed from the raw rows by a script of my own.
4. Handover parts: each number in the cost section traced to its source file and recomputed; theory labelled.
5. Stand-in limits: no emulator or quinn stand-in time quoted as a phone's or reader's wait.
6. Code: lab-get flags tests rerun, one mutant redone; nothing outside the brief changed (diff against `claude/release-v0`).
7. The advocate's case weighed against the verdict; end: ready to merge (branch, commit) or blockers with fix rows appended to the queue file.

## Resume

2026-12-23 04:31 UTC: 04:50 UTC: pre-registration checked (e8aec4745 before run 51221367734, page additions only after); outcomes recounted from raw rows by an own script, match; parts traced. Advocate subagent running. Next: rerun lab-get tests + one mutant in a worktree at 90f7cf3ba, then review.md
2026-12-23 04:28 UTC: claimed. Next: the brief.

## Result

Done: blind review of `claude/frames-over-http3-design` `90f7cf3ba` (PR 701), `docs/queue/FRAMES-OVER-HTTP3-DESIGN-REVIEW/review.md`; advocate for (a), written before the verdict, `advocate.md` beside it (`7e1ebcd9b`).
Holds: page `e8aec4745` registered before run 51221367734 (head `dbdc319c5`), only additions after; the counts recomputed from the raw rows by an independent script (fill 20/20 moved, frame-by-frame 10/10 drops and 5/10 returns, WebTransport 20/20 died with one re-dial; the 9 "moved with none open" recomputed); the handover's parts traced to `network-change.md`, `fill-cut-cost.md`, `design.md`; no emulator time quoted as a phone's.
Code: lab-get tests and the handover/emulator tests rerun green; two mutants redone (root escape, in-flight), both killed; product lines all behind `lab-get`.
B1: the recommended phone trial sets the HTTP/3 fill against WebTransport as shipped, not at its best: the client's network-change re-dial (`change=redial|recycle`, off by default) is not an arm. m1 parts of the wrong whole (1.77–2.90 s switch→ready, not 1.6–2.7 s); m2 `docs/lines/transport.md` 12 945 B, over 12 288; m3 "50–100 client lines" underived; m4 `lab_get.rs` copied, not merged, from `claude/htj2k-transports`.
Appended FRAMES-OVER-HTTP3-DESIGN-FIX and its review; FETCH-FILL-PHONE-TOOLS's brief told to carry the two (a) arms. Not ready to merge. No line doc updated: a review has no output branch.
Owner, in plain words: the emulator result is sound. The proposed phone test should also race the reconnect-on-network-change setting the client already has. If HTTP/3 still wins, the second wire earns its place; if not, a setting suffices.
