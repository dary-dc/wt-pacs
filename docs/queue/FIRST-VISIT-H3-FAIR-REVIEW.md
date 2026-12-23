state: done
started: 2026-12-23 02:23 UTC
heartbeat: 2026-12-23 02:27 UTC
by: 7AYZwTez
outputs: docs/queue/FIRST-VISIT-H3-FAIR-REVIEW/findings.md at 936568c6b; reviewed claude/first-visit-h3-fair c061fe6f8, PR 700, not merged

## Plan

Blind review (§Reviews of `queue-measure-2026-12-22.md`) of `claude/first-visit-h3-fair` c061fe6f8 (PR 700) against FIRST-VISIT-H3-FAIR's brief.
1. Protocol before the counted run: 2ea890107/9eb0a2e65 against the rows' first counted visit time.
2. Rows what the page says: arms, delays, 7 rounds, the seeded order, misses/VOIDs, fixtures.
3. Recompute every headline (−1.01/−1.06/−1.08, −0.51/−0.54, preload 2.0/1.5, wins per round) from the raw rows with my own script.
4. Claim inside fixtures: downloader page not viewer, userspace relay, browser TCP congestion control; the verdict on the held diff scoped.
5. Each arm at its best: nginx (CUBIC, HTTP/2 settings), quic-go, the HTTPS record arm; the rig's code read (TUN=1 in run.mjs) for a bias.
6. Nothing outside the brief changed (diff stat); docs placed per CLAUDE.md; line doc size.
Ends "ready to merge: branch, commit" (not merged) or blockers with fix rows appended. Cannot rerun the 84 visits as a check (no time quoted from me); a smoke rerun only if a doubt needs it.

## Resume

2026-12-23 02:27 UTC: findings pushed 936568c6b (no blocker, m1-m4); next: ledger.py done
2026-12-23 02:23 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Blind review of `claude/first-visit-h3-fair` at c061fe6f8 (draft PR 700 into `claude/first-visit-round-trips`).
Protocol pushed 02:11:15 UTC, rows 02:18:35 (GitHub's push times; the rows carry no clock). 84 visits, 1 VOID, no drop in any tally; the Williams order matches `lab/order.mjs`.
Every headline recomputed from the raw rows with an own script and matches: −1.01/−1.06/−1.08 round trips (page/config/session) with the preload, −1.03/−0.51/−0.54 without; preload cost 2.04 (HTTP/2) and 1.50 (HTTP/3); paired wins 6/6, 7/7, 7/7 and 5/7, 7/7, 7/7.
The pre-registered row (1) is met, so "take the held diff" follows; no arm found below its best (one relay and queue, nginx's TCP on CUBIC, pages identical but the one preload line).
m1: the "about half a round trip, the viewer's shape" gain is 8/14/67 ms = 0.20/0.17/0.42 RTT at 40/80/160 ms, misses the "wins" rule at 40 ms, and the viewer's preloads differ; m2: single-round figures unlabelled (round 0's); m3: no wall clock in rows, a Resume time slip; m4: `docs/lines/release.md` 12 676 B inherited from the base. Wording only: no fix row.
Gate: stops at its prerequisite (transport WASM needs wasm-pack, not installed by rule), as the row's own; `node --check` and comment budget ok; transport line doc 12 288 B. No 84-visit rerun. Line doc not edited (a review owns no branch).
Findings: `docs/queue/FIRST-VISIT-H3-FAIR-REVIEW/findings.md`.
Ready to merge: `claude/first-visit-h3-fair`, `c061fe6f8`.
For the owner: the re-run is sound and its "turn on HTTP/3 with the DNS record" follows its own rule; on the shape closest to the viewer the gain is small at ordinary delays (8 to 14 ms), the queued viewer test says what a reader gets.
