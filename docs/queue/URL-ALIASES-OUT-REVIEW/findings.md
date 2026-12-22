# URL-ALIASES-OUT-REVIEW: findings (2026-12-22)

Blind review of `claude/url-aliases-out` at `4a03ea707` (PR 685, base `claude/release-v0` at `524e57ed0`, its tip today),
against URL-ALIASES-OUT's brief (`docs/queue-measure-2026-12-22.md`) and §Reviews. The reviewer wrote none of it.

## Fixtures and limits

One cloud container: Node 22.24, the pre-installed Playwright Chromium headless (SwiftShader), loopback. No `wasm-pack`,
so `scripts/gate.sh` stops at its prerequisites here (not installed, per the procedure); the gate was read from CI
instead (below). Not run here: the WASM client's arms, `demo-check.mjs` (needs the demo set), Firefox. Behaviour only:
nothing here is timed.

## Claims rerun (measured)

* Fail first: the tip's `client/view/presets.test.mjs` on the parent's `presets.js`: 4 pass, 1 fail; the tip's
  `lab/viewer/levers.test.mjs` on the parent's `levers.js`: fails. Both pass at the tip.
* `node --test client/view/*.test.mjs client/viewer/*.test.mjs` at the tip: 36 of 36.
* `client/viewer/crafted.mjs` at the tip: every arm ok but `?client=ws`, which fails the same way on the parent here
  (`client/transport/ts/dist/ws-session.js` not built in this container): not this change.
* `scripts/comment_budget.sh` at the tip: ok.

## Mutants redone (measured), each killed

| mutant | killed by |
|---|---|
| `RETIRED` without `window` | presets.test.mjs |
| `RETIRED` without `fill` | presets.test.mjs |
| refuse only the old values (`fill=0`, `window=v0`) | presets.test.mjs (`fill=1`, `window=release`) |
| `?preset=` beside an alias wins instead of refusing | presets.test.mjs |
| `levers.js` back to `q.get("fill") === "0"` | levers.test.mjs (exit 1) |
| the parent's `viewer.js` (the `?view=` refusal back) | crafted.mjs, `?view=page opens the one view` |

## Scope

24 files, each a setter, a refusal, its test or a doc the brief names. `lab/cert-swap/swap.sh` drops `--fill 0`
rather than renaming it: correct, `check.mjs --restart` opens `?preset=on-demand` itself (`check.mjs:542`).
`lab/av1/delivery/total-time/run.mjs` sends `preset=on-demand` to a viewer variant only for `--fill 0`, else nothing;
the viewer ignored `fill=N≠0` before, so a viewer variant's link opens what it did. Its non-viewer pages keep their own
`?fill=N`, which no product code reads. `lab/view-dk/opening/*.patch` still carry the old refusal as context: dated
records against `2c3c2a687`, pinned history like the brief's `lab/proposals/*`. Simpler form: the change is one list
and one `find`; none simpler seen.

## Links shared outside (the brief's extra)

`git log --all -p` of `README.md`, `client/README.md`, `deploy/README.md`, `docs/CLIENTS.md`: every link with a host that
carries `fill=`, `window=` or `view=` is loopback, `http://127.0.0.1:8765/?overlay=1&fill=0` (the demo's step 5,
12-02 to 12-22). The only non-loopback links are the deploy's templates `HOST/?series=$FIRST[&client=ws]` and
`HOST/?series=$WHOLE[&client=ws]`, which carry no alias. So no link the README ever offered for sharing breaks
(read, not proven: a link the owner typed by hand is not in the history). An old `?fill=0` or `?window=v0` link
now stops with `refused: ?fill — ?preset= names the data usage: on-demand, nearby, wider, whole-series`, which
names its replacement; an old `?view=page` link opens the viewer.

## Minors

* m1. `lab/window-strip/time.mjs` and `total-time/run.mjs` (`view: a.view`) still send `?view=worker`, now read by
  nothing. Harmless; left for whoever next edits them.

## Blocker

* **B1. CI's gate is red.** `4a03ea707` pushed unchanged to `claude/release-url-aliases-out` (§Merges): run
  51199521024, job `gate` failed at its second step: `docs/lines/client.md is 12513 bytes, over 12 288` (12 282 on
  the parent `524e57ed0`; the PR's new line adds 231). The `deploy` job passed. Because the gate stops at the first
  failure, none of its later steps (the client bundles, tsc, server tests, the viewer checks, the WASM arms the
  work row could not run) has run on CI for this change: they are unverified, not failed.

Fix rows appended: URL-ALIASES-OUT-FIX (B1, m1) and URL-ALIASES-OUT-FIX-REVIEW.
