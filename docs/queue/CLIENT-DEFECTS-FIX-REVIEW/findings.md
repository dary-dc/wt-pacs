# CLIENT-DEFECTS-FIX-REVIEW: findings

Blind review of `claude/client-defects-fix` `29f66f1fc` (PR 621, draft, into `claude/release-v0` `aa8e4958e`), against the brief
(`docs/queue-measure-2026-12-22.md` §CLIENT-DEFECTS-FIX), `docs/queue/DEFECT-HUNT/page.md` C2, C3 and
`docs/queue/DEFECT-HUNT-REVIEW/findings.md` m1, m2. Reviewer: a session that wrote none of it (2026-12-22, 03:30 to 03:55 UTC).

## Reran (measured, this container: node 22.24.0, no WASM toolchain)

| claim | result |
| --- | --- |
| `downloader.test.mjs`, `controller.test.mjs` green on `29f66f1fc` | yes (controller 78/78; downloader `ok`) |
| C2's test fails with `downloader.js` at the tip | yes: `"lost":false` |
| C3's test fails with `controller.js` at the tip | yes: `painted: htj2k-level` |
| the two tests are `6719c6f9c`'s, ungated | yes: only the `defect` prefix and the module key changed (the key, as the fix row says) |
| the diff | 5 files: the two fixes, the two tests, `docs/lines/client.md` (one dated paragraph); `docs/client/design.md` untouched (§Rules line 54 already says what the fix does) |
| comment budget | ok |
| the gate's 20 node suites | 17 pass; `client/transport/ts/test/run.mjs`, `lab/client-telemetry/test/{run,session}.mjs` fail on `aa8e4958e` too (no built WASM client) |
| `scripts/gate.sh --quick --brief` | stops at prerequisites: `missing client/transport/wasm/pkg/transport_wasm_bg.wasm` (not built here, not installed: procedure step 6); log `gate.log` |

PR 621's head has no check run (`gate.yml` does not run on this branch), so no full gate has run on this change.

## Mutants (redone here, one at a time)

| mutant | test |
| --- | --- |
| C2: `lost = !(err instanceof DialError)` | fails |
| C2: `fail(index, reason, false)` | fails |
| C2: `lost = true` in the catch (m2's other form) | passes: equivalent unless `resuming` rejects (`resume()` catches its dials; *theory*) |
| C2: `let lost = true` | passes: equivalent (read only when `live()` threw) |
| C3: no `store.drop(i)` | fails |
| C3: `store.drop(k)` for `drop(i)` | fails |
| C3: slice `i` not withheld | fails |
| C3: slice `i` not added to `#failedChecks` | fails (`exact: false` missing) |
| C3: `repaint()` on `k === current` for `i === current` | **passes** (m1) |

## Blocker

* **B1 (C3 not closed for one arrival order).** A level picture of slice `i` arriving *after* its whole checked false is put and
  painted: `take` checks only `store.has(whole)`, and the whole is withheld, not held. Reproduced (measured, a probe test in
  `controller.test.mjs`, not committed): `take(frame 3, exact false)` then `take(levelPicture(0))`, `repaint()` →
  `painted: htj2k-level`, no `withheld` event. That is C3's reader-visible defect — a preview painted under its mark where
  `docs/client/design.md` §Rules line 54 says "the slice clears, marked NOT EXACT" — on the other order; `take`'s own guard for
  "a late level picture" shows the order is expected. The fix row named it as a suspicion. Smallest fix, tried here: in `take`,
  before the `exactSlices` line, `if (this.#failedChecks.has(k)) return void (this.#count(f.info), f.ack?.());` — the probe
  passes and the suite stays 79/79.

## Minor

* **m1.** No test holds the controller's own repaint in `#failedCheck`: C3's test calls `c.repaint()` itself, so `i === current`
  → `k === current` survives. Add the assertion without the test's repaint (or check `painted` before it).
* **m2.** No full gate has run on this change (no CI on the branch, no WASM here); the merging review's merged-tree gate is the
  first.

## Simpler form

C2 could read `const s = await live().catch((err) => err); if (s instanceof Error) return fail(index, reason, s instanceof DialError);`;
not simpler enough to ask for. C3's `for (const j of new Set([k, i]))` is the shortest form that keeps a flat series unchanged.

## Fix rows appended

CLIENT-DEFECTS-FIX-2 (B1, m1) and CLIENT-DEFECTS-FIX-2-REVIEW, in the queue file. Nothing merged (the row says not merged).
