# REPORT-RENDERER-UNKNOWN-REVIEW: findings (2026-12-26)

Blind review of `claude/report-renderer-unknown` `4abf36d05` (PR 1036, from `claude/paint-restore-status` `b200641de`), against its brief and plan in `docs/queue-measure-2026-12-22.md`.

Fixtures: this container, Node 22.24; stub inputs, no browser, GPU or phone; no time is quoted.

## Claims rerun (measured)

* 37 of the 41 Node suites `scripts/gate.sh` names pass on `4abf36d05`. The 4 that do not (`client/contract/run.mjs`, `client/telemetry/test/run.mjs`, `client/telemetry/test/session.mjs`, `client/transport/ts/test/run.mjs`) have no file here because an earlier gate step builds them. That is the same prerequisite the row named, not this change.
* `scripts/gate.sh --brief` stops at its prerequisites: `missing client/transport/wasm/pkg/transport_wasm_bg.wasm` (`gate.log`). CI did not run.
* Merged `--no-ff` onto `claude/release-gather-13` in a scratch tree: no conflict; `screen.test.mjs` and `telemetry.test.mjs` pass; `docs/lines/client.md` is 12 283 bytes (limit 12 288). Comment budget ok; no whitespace errors; author and committer are as `CLAUDE.md` names, with no trailers.

## Mutants redone on `client/viewer/screen.js` (measured, `screen.test.mjs`)

| mutant | result |
|---|---|
| `name: renderer ?? error ?? null` (the old form: the error becomes the renderer's name) | killed |
| `name: renderer ?? "starting"` | killed |
| `shows: renderer ?? error` (no "starting") | killed |
| restore pattern `/^worker: /` (m1) | killed |
| `shows: error ?? renderer ?? "starting"` | survives; equivalent, because `view-worker.js:66-69` never sends `renderer` and `error` together |

## Status line text (read from the code)

Before the change, `rendererName = renderer ?? error`, starting as `"starting"`. After it, `shows = renderer ?? error ?? "starting"`. For each event shape the view worker sends (`{renderer: string}`, `{error: string}`) and before any event, the shown text is the same, and so is `softwareRenderer`'s "(software)". The lab hook's `rendererName` returns `shows`, so it is also unchanged. A context lost in the middle of a visit goes through `failed`, not `renderer`, so a renderer that was named stays named in the report.

## Nothing outside the brief

Five files changed: `screen.js` (`rendererOf`), `screen.test.mjs`, `viewer.js` (three uses), the telemetry ADR's field row, and the line doc.

Simpler form: the brief's first option (keep the name apart from the error in `viewer.js`) is what was done. The pure helper in `screen.js` is what lets Node test it. Nothing simpler gives the same behaviour.

## Minors (no fix row)

* m1: no test reaches `viewer.js`'s line `deviceOf(…, renderer.name)`. A mutant passing `renderer.shows` there would pass every Node suite, because no test loads `viewer.js` (grep for its importers). The brief's check (a test seen failing with the fix removed) is met through `rendererOf`. Covering the line would need a browser check of the report. This is a test gap, not a defect a reader pays for.
* m2 (theory, not observed): if the painter names a `null` renderer (`getParameter` on a context lost between its restore and the read), the status line now says `renderer starting` where it used to say `renderer undefined`, and the report says `null` where it used to say `hardware`. Both are better, and the case is not reached in any test.

## Verdict

ready to merge: claude/report-renderer-unknown, 4abf36d05
