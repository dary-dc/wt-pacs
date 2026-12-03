state: done
started: 
heartbeat: 2026-12-03 14:30 UTC
by: FjrUgkcg
outputs: claude/work-ledger docs/queue/WINDOW-TWO-DESIGNS/page.md (the one page) and check.py (the first-pass wait re-derived); docs/lines/client.md §Open 2. Docs only, no PR.
## Resume
Done. Read docs/design/window.md at claude/window-v1 562ac5f50 and WINDOW-BLIND-DESIGN/design.md at claude/work-ledger f6ad3771a.
Nothing left. The decisions it lists are the owner's; its first test (J1 with two existing server flags) has no row yet.
## Result
* Agree (likely sound): the whole series kept coded on the device, only frames near the reader decoded; a 30 s-of-link
  cost cap, no rule resting on memory; every slice shown; exact frame on request; DBT at G 1; a first pass on a slow link
  is link-bound; an ask must not end the run. The blind design saw v0 in the code first, so the core is not independent.
* Differ: the jump guard. First: ranked streams, a wire change (PR 473's try failed, M; its fix a fit, T). Blind: the
  send window following cwnd, measured ×0.32–0.90 of today's ask in 25 of 28 cells (M, WIRE.md). Evidence: the cap first.
* Decoded behind: fixed 6 (TAIL) over by-speed 3–7 (blind): same model, the decode rate caps the pace, simpler wins.
* window.md's "1.2 s from the open" is from the opening window held (2.8 s); from the open both wait 4.1 s, and ~4.1 s
  of looking removes it with the background fetch (not ~9 s), today 1.3 s regardless (D, check.py).
* Missed: blind, the kept frame's check (O5) and v0's measured faults; first, looking time as the lever, the next series,
  the slider's held mark.
* Fixtures: dbts_b1 view (largest, 107 MB exact), dbts_c1; one phone, one cloud host, nominal links; nothing run.
* Owner: (1) J1 re-run with --send-window-follows-cwnd --fill-resumes-after-asks before any wire change; (2) O5 yes;
  (3) the exact frame pauses the fetch; (4) 6 behind, fixed; (5) the thumb drag as today. Plain words: page.md's end.
