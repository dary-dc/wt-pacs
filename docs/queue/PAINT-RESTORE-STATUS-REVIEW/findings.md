# PAINT-RESTORE-STATUS-REVIEW: findings (2026-12-26, blind)

Work read: `claude/paint-restore-status` `b200641de` against its parent `ec0c3786c` (7 files, +24 −13), against
PAINT-RESTORE-STATUS's brief. Nothing outside the brief changed (the line doc's hunt line is the review's m1 it names).
The simpler form looked for: P1 is one pattern, P2 one function taken out and one emit; none found simpler.

## Reruns (measured, this container, Node 22.24; stub WebGL2 and a stub paint module; no browser, GPU or phone; no time)

* `paint-worker`, `view-worker`, `screen`, `telemetry` suites: all pass at `b200641de`, and on a scratch merge of it
  into `claude/release-gather-13` `f85ee6319` (clean, `cad6eb80f`, not pushed). All 29 Node suites `scripts/gate.sh`
  names pass at `b200641de`; comment budget ok; `docs/lines/client.md` 12 277 bytes on the merged tree (≤ 12 288).
* `scripts/gate.sh --brief`: stops at prerequisites, `client/transport/wasm/pkg/` missing (its build downloads a
  tool; not done here, the procedure's step 6). `gate.log`. CI did not run (the PR is not into `claude/release-v0`).

## Mutants (mine, each applied alone, the suite rerun)

| mutant | suite | result |
|---|---|---|
| P1 removed: `e.startsWith("worker: painter: ")` | screen | fails |
| P2's name not passed: `onRestored()` | paint-worker | fails |
| the emit removed | view-worker | fails |
| `restored` emitted before `renderer` | view-worker | fails |
| P1's pattern widened to `/^worker: /` (every worker error cleared at a restore) | screen | **passes** (m1) |
| P1's pattern without its colon, `/^worker: paint/` | screen | passes (harmless: no other worker scope starts `paint`) |

## device.renderer after a restore (measured, Node; `restore-device.mjs` here)

The real paint module on a stub context lost at start and given back as `Google SwiftShader`, fed to the real
`deviceOf` with `viewer.js:426`'s handler:

| | lost at start | after the restore |
|---|---|---|
| parent `ec0c3786c` | `hardware` (name: the loss) | `hardware` (the loss kept) |
| fix `b200641de` | `hardware` (name: the loss) | `software` |

## Findings

* **F1 (pre-existing, low; not this fix's).** While the renderer is unknown — WebGL2 not available, or the context lost
  at start and not yet back — `viewer.js:426` stores the error as `rendererName` and `viewer.js:233` passes it to
  `deviceOf`, which calls any name not matching `softwareRenderer` `hardware`: a report from a browser with no WebGL2
  says `device.renderer: "hardware"`. The table's first column shows it on both trees. `telemetry.test.mjs:189` pins
  `null` as the unknown renderer's report. Fix row REPORT-RENDERER-UNKNOWN.
* **m1 (test gap).** No test pins P1's bound: clearing every `worker: ` error at a restore passes. One assertion in
  `screen.test.mjs` (a `worker: open: …` before the restore stands after it). Folded into REPORT-RENDERER-UNKNOWN.

Verdict: ready to merge: claude/paint-restore-status, b200641de. F1 and m1 do not block it: F1 is older than the fix
and m1 guards code that is right as built.
