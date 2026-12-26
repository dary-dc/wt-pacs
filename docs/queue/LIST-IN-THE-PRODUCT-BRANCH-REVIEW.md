state: done
started: 2026-12-26 23:20 UTC
heartbeat: 2026-12-26 23:34 UTC
by: A69FkyDs
outputs: claude/work-ledger a98ace920 (findings, fix rows); reviewed claude/list-in-the-product 9efbea46d, PR 1039: not ready, B1 B2

## Plan

Decided by §Reviews and the work row's brief (amended 12-26 18:55): a blind review of `claude/list-in-the-product` `9efbea46d` (PR 1039).
1. Scope: the diff from `1a5f52324` read file by file against LIST-PROPOSAL steps 1-3 and the brief; nothing outside it (no lab arm, no raise, asks and runs kept).
2. Claims rerun: server crate tests, node and TS unit tests, tsc, comment budget; the gate as far as the container runs it.
3. Mutants redone: each of the result's claimed mutants by hand where feasible, a failing test named for each.
4. The brief's cases checked in code and test: switch off = today's bytes; old page/new server; new page/old server; begun frame neither paused nor raised; WebSocket keeps today's messages; the bound's wait ends on a message.
5. The simpler form looked for; lines counted again.
Ends "ready to merge: branch, commit" or fix rows (fix + review appended to the queue file), findings in `docs/queue/LIST-IN-THE-PRODUCT-BRANCH-REVIEW/findings.md`.

## Resume

2026-12-26 23:24 UTC: 23:35 diff read (server, page); B1 candidate: the walk writes at the asks' rank (earlier above later), so a new want's head ranks under every frame begun before, against the proposal's Ranks::take; M1 candidate: an old WASM page stops reading control at {op:list} under --list-default. Gate running in a scratch worktree of 9efbea46d. Next: tests rerun, mutants, findings.md.
2026-12-26 23:20 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: blind review of `claude/list-in-the-product` `9efbea46d` (draft PR 1039 into `claude/release-next`, base `1a5f52324`); not ready to merge: two blockers, fix rows appended. Findings: `docs/queue/LIST-IN-THE-PRODUCT-BRANCH-REVIEW/findings.md`.
B1 (read; cost theory): the walk writes at the asks' rank (earlier above later), so a newer list's head ranks under every frame an older list began, against the proposal's `Ranks::take`; the bounded trial's L ranking, which lost the r150 small jump (1 182 against 794 ms, measured); this build's jump is unmeasured. The result's "the rank repair has no object" does not hold.
B2 (read): under the list `serveKeep` is never reached, so the Wider and Whole-series presets keep nothing past the decoded frames; unsaid, untested.
M1: an old WASM-client page's control reader stops at `{"op":"list"}` under `--list-default`. M2: four of twelve mutants redone survive (the opening-ask path's `list`, a stop during the write, two page lines). M3: the brief's old trace with the switch off not produced. m1-m4 minors.
Rerun: series-server 216, lab-levers 241, fod 8, TS client tests, product build to its pin, tsc, downloader and consumer tests, comment budget, patch check: all pass; links' 3 unresolved are the base's.
Not run: `scripts/gate.sh` past its prerequisites (no WASM pkg here, nothing installed; log in the findings' folder); CI (none on PRs into this base); any timing, browser or phone.
Appended: LIST-IN-THE-PRODUCT-BRANCH-FIX and its review; DEPLOY-WITH-LIST now also needs the fix's review. LIST-UNDER-CUBIC began at 23:21 on the unfixed tip: the fix's review says whether its cells need a rerun.
No line doc changed: a review has no output branch. Fixtures: none timed; code read at `9efbea46d`, tests on one cloud container.
For the owner, in plain words: the list is built well behind its switch and today's viewer is unchanged with it off, but it is not ready. When you jump, the new images are queued behind the ones the server already started for the old position, which is the slowdown the earlier study found and fixed in the lab. And with the list on, the "Wider" and "Whole series" settings quietly stop keeping anything ahead. Both are small fixes, now queued with a review; nothing for you to decide yet.
