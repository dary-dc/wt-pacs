state: done
started: 2027-01-02 15:45 UTC
heartbeat: 2027-01-02 15:48 UTC
by: UNfa6ijC
outputs: claude/work-ledger be2245af88 (findings, note on LIST-DECISION-PAGE); PR 1115 reviewed, not merged

## Resume

2027-01-02 15:45 UTC: claimed. Next: the brief.

## Result

**Done 2027-01-02: holds, no blocker.** Blind review of `claude/list-under-cubic-again` `a146d256c1` (PR 1115, draft, not merged): `docs/queue/LIST-UNDER-CUBIC-AGAIN-REVIEW/findings.md`.
* Protocol and predictions pushed 12:02:45 UTC, the n = 6 decision 13:05:25, first counted visit 13:05:26 (GitHub's push log); §1–§4 only added to before round 0.
* Rows as the page says (240, rounds 0–5, arms' flags, VOID 3/120 each link). The reader's three outputs reproduce byte for byte; an independent pairing of FLICK gives the page's medians and intervals; theory recomputed by hand (0.39/0.55/0.71 s, today 0.75 s).
* Scope holds (two links, the relay since no `tc netem`, `cubic-restart` only, 6 rounds, no phone); no arm below its best; nothing in docs/app, docs/native or docs/client rests on these W figures.
* M1: the finding ("include Cubic in the next W measurement") had no action. A note on LIST-DECISION-PAGE's brief now asks for each W option's Cubic figure, labelled measured or theory. No measuring row added: LIST-W-ARMS is already running, and a Cubic run is owed only if the chosen W on these links is above 2 MiB.
* Minors for the gathering row: m1 T's c725 losses are 75–121 packets, not 75–110; m2 the Result does not say the gate stopped at its prerequisites and no CI ran (I reran links, comment budget and parse checks by hand, all as on the target); m3 L6's 277 ms low round trip is SMALL's; m4 the n decision pushed 1 s before round 0.
* Line doc not touched: the output branch is not this row's.
For the owner: the measurement is sound and its numbers check out. Under Cubic on the two long-queue links, lists only was never slower than today. At W 2 MiB it keeps its whole gain, at 4 MiB half, at 6 MiB none. Which W to use is still your decision.
