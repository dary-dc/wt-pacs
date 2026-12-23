# FIRST-DIAL-CLOSED-WAIT-FIX-REVIEW: findings (2026-12-23)

Blind review of PR 692, `claude/first-dial-closed-wait` `c851b1b1d` over `2078a05de` (#686). The reviewer wrote none of it.

## Scope

`git diff 2078a05de c851b1b1d`: three files. Product: one line, `if (closed) throw e;` after `await sleep(deadlines.redialMs);`
in `firstDial` (`client/transport/downloader.js`), no other loop touched. Rig: the clause `aCloseDuringTheFirstDialsWaitEndsThem`
(`client/contract/dispatch-rig.ts`) and its place in the list. Line doc: `docs/lines/transport.md`, three lines. Nothing else.
Commits authored and committed as CLAUDE.md names; no trailer. PR 692 open, draft, into `claude/release-v0`.

## Rerun (measured; cloud container, headless Chromium, the dispatch rig over TS with its fake transport; behaviour only, no time quoted)

| tree | clause alone | dispatch rig whole |
| --- | --- | --- |
| tip `c851b1b1d` | pass 3 of 3 | 758/758, twice |
| mutant: the line dropped (its `downloader.js` byte-identical to `2078a05de`'s) | FAIL "(2 dials)" 3 of 3 | 757/758, the clause the only FAIL |

The mutant fails only if the close lands inside the wait (a close before the refusal is caught by the older `closed ||`), so
the clause does land it there on this rig at `redialMs` 600.

## The simpler form

Looked for: the line is the least change. The older `closed ||` in the catch stays needed: without it a close during a failing
dial would still sit out `redialMs` before throwing. A loop guard (`while (!closed)`) would change what `firstDial` returns
on close. None found simpler.

## Not run

The dispatch rig over WASM and the gate whole: no `wasm-pack` nor wasm32 target in this container; the gate stops at its
prerequisites (`gate.log` here), and `client/contract/run.mjs` fails on the missing WASM build only. Run instead and passed:
the four `tsc` projects, `scripts/comment_budget.sh`, `client/transport/downloader.test.mjs`. CI's gate runs on a push to a
`claude/release-*` branch, not on this one.

## Findings

No blocker, no minor. Ready to merge: `claude/first-dial-closed-wait`, `c851b1b1d`.
