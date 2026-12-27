# REACT-NATIVE-RUNS-THE-PAGE-TRIAL-REVIEW: findings

Blind review (this session wrote none of the trial) of `claude/react-native-runs-the-page` at `4fcf98491` (PR 1011, draft
into `claude/app-docs-gather`), 2026-12-27, against the row's brief and plan and §Reviews of `docs/queue-measure-2026-12-22.md`.

## What was checked, and how

* **Order.** The protocol (§10) is at `70e6fffa2`, an ancestor of the counted run's commit `334706678` (*read*, `git
  merge-base --is-ancestor`). Between them §10 changed in three places: react-native-webgpu's version and C5's form,
  both labelled *corrected* with their reason; the iOS C2 mutant's process (`launchd_sim` to `SpringBoard`), not labelled (m3).
* **The verdicts recomputed** from the committed rows with the branch's `verdict.mjs`: run 52020444626 (both systems)
  byte for byte equal to the committed `verdict.jsonl`; run 52024681096 equal but for `done.json`, which its rows do not
  carry; run 52015946694 gives C5 false in both launches, as §11 reports. Deliveries recomputed from `run-counted.json`:
  224, 224, 224, 209 (at `334706678`) and 56 in every counted run (at `e0e8a17df`); Android's received bytes from
  `netstats.txt`: 70.7 MB and 71.1 MB at launch 1's hold, as quoted.
* **C1, the diff of each module against `client/`.** At `2c2fc1849` (still `claude/release-v0`'s tip) the 8 files the
  bundle holds equal the release's; `unchanged.sh` rerun here (Node 22, `npm ci --ignore-scripts`): holds, and its own
  mutant fails it. **A mutant of my own**: one rewrite of `controller.js` added to `transformer.js`'s `REWRITES` (a
  line inserted before `export class Controller`): C1 still **holds** (`changed: []`). See B1.
* **Written anew, read and counted** (code lines as §Fixtures counts them): view-scope.js 92, worker-scope.js 22,
  painter.js 137, App.js 147, lib.rs 162 plus 11 attribute lines, as §11 says. Not in §11's list:
  `wasm-glue.js` (a stand-in Metro puts in place of `client/decode/wasm-glue.js`, B1), `view-worker-entry.js`,
  `rn-globals.js`, `index.js` (2, 1 and 4 lines: m4).
* **C4, C5, C6 read in the code.** C4: Rust's XXH3 over the store's own buffer against the metadata's digests; the
  flip mutant changes a byte after the decoder's own check, as §10 says. C5's corrected form: an address in the set the
  C++ object lent and has not had back; a copy, from Hermes or from the copy mutant, cannot share a live Rust
  allocation's address, so the form is sound. C6: `paint.wgsl` read back against `voi.js`'s table at each sample; it
  tests the shader's sampling and lookup, not the table itself (the table is `voi.js`'s, unchanged).
* **C7 and the mutants redone in CI**: the trial's workflow copied to `.github/workflows/react-native-page-review.yml` on
  `claude/react-native-runs-the-page-review` (`571a165a1`, a push to that branch only), the built app then read for a
  web view. Results below.
* **Nothing outside the brief changed**: the diff is the app, its workflow, its rows, the evidence page, the line doc,
  and the lab workspace's member line. Merged onto `claude/app-docs-gather` in a scratch tree: no conflict, every line doc
  within 12 288 bytes, `scripts/comment_budget.sh` ok.

## Blockers

**B1. C1 cannot see what the bundle changes, and the list misses a swapped module.** C1 (`unchanged.sh`) compares the
work tree's files that the source map names with the release; the bundle's text passes through `transformer.js`'s
`REWRITES` and `metro.config.js`'s `SWAPPED`, which C1 does not read. Shown: a bundle-time rewrite of `controller.js`
passes C1. And `SWAPPED` replaces two modules, not one (`metro.config.js`'s comment says "the only module swapped is
the painter"): `client/decode/wasm-glue.js`, which `controller.js` imports for its ledger, is replaced by a three-line
stub. §11's list names neither the stub nor the swap; the brief asks "each change written down with its reason".
*Fix, the simplest form:* `unchanged.sh` reads both tables from the two config files and its row names every swapped
and every rewritten `client/` file, holding only when the row's list is the page's; its new mutant (a rewrite added to
a file the page says runs unchanged) must fail it. §11's list names `wasm-glue.js` as replaced by a stand-in, with its
reason; the `metro.config.js` comment is corrected. Run on a laptop or a runner, C1 alone: no emulator needed.

**B2. The measured result did not reach the page's answer, §1 or the app page.** §10's outcome table says "all hold →
§1's verdicts corrected to what ran"; §11 lists the corrections, but §1's rows still say `consumer.js` "changed: its
port…" and `view-worker.js` "changed: its messages and its painter", The answer's counts (738 unchanged in form B)
still leave `consumer.js` among the seams replaced, and `docs/app/README.md`'s React Native row still calls the no-web-
view route *derived*. CLAUDE.md §Docs: a result changes, in the same commit, the line it moves. *Fix:* §1's two rows
and The answer's form-B counts corrected in place (*corrected*, with the trial's run), the README's row moved to
*measured* (emulator and simulator, behaviour only), with its link.

## Minors (for the gathering row)

* m1. §Fixtures and limits still reads "Nothing built or run; no phone, emulator or simulator" (the theory page's);
  the trial's fixtures are in §10 and §11 only.
* m2. §11's C2 cell "the uid received 70.7 MB by the hold" stands under "launch 1 / 2"; launch 2's `netstats.txt` is
  cumulative over launch 1's five runs (990.5 MB, 354.4 MB at `e0e8a17df`), so only launch 1's is the fill's.
* m3. The iOS C2 mutant's process changed after `70e6fffa2` without a *corrected* label.
* m4. Small files written anew not counted in §11's list (entry, globals, index; 7 lines).
* m5. The Rust core is built from the branch's `client/native` (its base, `claude/app-docs-gather`, carries the client
  socket's receive buffer, 37 lines not in the release), while the JavaScript is the release's; §10 names only the latter.
* m6. Android's C2 ties the app's UDP socket and the uid's received bytes, not the bytes to that socket (iOS does, by
  the packets' source port); the uid's bytes are every protocol's.
