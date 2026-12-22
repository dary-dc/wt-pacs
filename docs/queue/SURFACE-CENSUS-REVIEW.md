state: done
started: 2026-12-22 22:59 UTC
heartbeat: 2026-12-22 23:04 UTC
by: 6bHSuQ4D
outputs: findings docs/queue/SURFACE-CENSUS-REVIEW/findings.md (ledger 005e85c2a); PR 677 not merged; SURFACE-CENSUS-FIX appended

## Plan
Decided: blind review of PR 677 (`claude/surface-census` f84f707bb) by §Reviews; not merged.
1. Read docs/surface-census.md and its lists; for each candidate (P1-P6, W1-W4, U1, S1-S2, the renames) search for a use the census missed:
   lab/, device kit, native client, tests, docs/WIRE.md and docs/CLIENTS.md (the contract an embedding application reads), README, deploy/.
2. Re-check the census's claims at release-v0 524e57ed0 by grep; the two defects (DEPLOY-EXACT-WEBSOCKET, SESSION-CLOSE-ON-LEAVE) read against compose and the page.
3. Code: lab/surface-census harness read; nothing in the product changed (diff stat); the gate's reachable steps.
4. Findings in docs/queue/SURFACE-CENSUS-REVIEW/findings.md; a candidate with a found use is named for its fix row to keep; blockers append a fix row and its review.
Checked by: each finding cites file:line at the census's commit.

## Resume

2026-12-22 22:59 UTC: claimed. Next: the brief.

## Result

Done: blind review of PR 677 (`claude/surface-census` f84f707bb); not merged; findings in `docs/queue/SURFACE-CENSUS-REVIEW/findings.md` (ledger 005e85c2a). Read at base 524e57ed0; the harness not rerun, its rows read against every claim (16 runs, never-run lists consistent); nothing in the product changed; gate not run here (the census's own log: no WASM build).
Blocker B1: P4's "the page reads `seen`" is false: `check-view.js:97` reads `stats().exact`, and `seen` has no per-route exactness; the lab reads that split (`levers.js:66` → top-first `run.mjs:382`, two lab pages, the dispatch rig). P4 stays unless the lab counts the split itself. SURFACE-CENSUS-FIX and its review appended (the page corrected in place).
Uses found, for the trim rows: M1 `?fill=0` is taught in README; an old link ignored would silently fill the whole series, so an old alias is refused by name; M2 `View.connect`'s one-call form is the app's documented start and `viewer.js:350`'s, so it stays or is named an app change; m1 `progress.at` is on the app's event; m3 four more lab callers of the two server flags need `lab-levers`.
No use found: P3, P5 (both clocks epoch), W1–W3 (native client and device kit send none; WIRE.md publishes them, refusal by name covers outside clients), W4, S2. D1, D2 confirmed by reading.
Minor: P6's "never run" is the viewer checks' scope (the gate's paint check runs it); exact and a drop not run; row names in docs/; the line doc's "everywhere" widens "phones and desktops". No line doc updated: a review has no output branch of its own.
Fixtures and limits: reading only, one commit; no run here.
For the owner: the census holds up. One of its "nothing lost" claims is wrong: a lab count of exact frames by route would vanish, so that trim waits. Two more trims change things outsiders see, an old `?fill=0` link and the app's `connect`; they now keep or refuse rather than silently change. The rest is safe to trim.
