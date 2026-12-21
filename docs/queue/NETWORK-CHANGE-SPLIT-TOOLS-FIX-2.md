state: done
started: 2026-12-21 22:39 UTC
heartbeat: 2026-12-21 23:04 UTC
by: 8f4xzWN5
outputs: claude/network-change-split-tools 41066cd87, PR 583; CI gate run 50917515384

## Resume

2026-12-21 22:45 UTC: fix, tests, README, line doc at 41066cd87 on claude/network-change-split-tools (PR 583) and claude/release-network-change-split-tools for CI's gate (run 50917515384, in progress). Next: read that run, commit gate.log/by-hand.log, done
2026-12-21 22:43 UTC: fix and four tests at 646e8ffc5 (PR 583's branch); 6 mutants killed, probes [2..8] and 2 dials (ledger: mutants.txt, probes.txt). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-FIX-2/gate.log, line doc, done
2026-12-21 22:40 UTC: fix + 3 tests pushed at 56f32614f (green x3). Next: mutants (reset removed; reset on failure; online redial-only), the review's probe re-run, gate --brief, line doc, PR 583 comment-free update
2026-12-21 22:39 UTC: claimed. Next: the brief.

## Result

Done 12-21. The fix review's M1 and m1 are closed on `claude/network-change-split-tools` 41066cd87 (PR 583, draft, not merged).
M1: with `change=redial`, an idle re-dial that opens now resets the re-dial budget (`if (idle) redials = 0` in `resume`). A refused dial still uses one try, so a dead network stops after five. The review's probe now gives dials `[2,3,4,5,6,7,8]` (was `[2,3,4,5,6,6,6]`), and its first probe gives 2 dials.
Tests (`downloader.test.mjs`, four new): seven idle changes make seven dials; five refused re-dials end, and a later change dials nothing; a re-dialled session that dies before a frame still uses up the budget; m1, `online` recycles under `change=recycle`.
Mutants, all six killed: the reset removed; the budget given back on a failure; the budget reset before each try; `online` running only the redial option; a reset on every successful dial; `lost()` defaulting to `idle = true` (the fix review's survivor A, now killed).
The viewer is unchanged with neither key: `idle` is true only from `change=redial`, and `client/viewer/` is not in the diff.
Gate: `--brief` stops at its prerequisites here (no WASM client). By hand, the touched steps are green (`by-hand.log`). CI's gate and deploy jobs are green on 41066cd87 (run 50917515384, via `claude/release-network-change-split-tools`).
Fixtures and limits: fake transports in node; no browser, no phone, nothing timed.
Files: `docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-FIX-2/` (mutants.txt, probes.txt, gate.log, by-hand.log). The README and `docs/lines/transport.md` are updated on the branch.
For the owner: when the lab's faster reconnect is switched on, every network change now gets a fresh connection, however many come in a row. A network that refuses connections still stops after five tries. NETWORK-CHANGE-SPLIT-TOOLS-FIX-2-REVIEW is next.
