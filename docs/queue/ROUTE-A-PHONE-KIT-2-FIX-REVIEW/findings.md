# ROUTE-A-PHONE-KIT-2-FIX-REVIEW: findings

Blind review, 2026-12-28, of `claude/route-a-phone-kit-2-fix` at `f84cdae05` (draft PR 1086 into `claude/route-a-phone-kit-2`)
against `a3b295fe9` and `docs/queue/ROUTE-A-PHONE-KIT-2-REVIEW/findings.md` B1, B2, M1, M2. The reviewer wrote none of it.
Nothing was run on a phone or an emulator here: every check is a read of the code and the committed rows, a test or a
mutant rerun in this container, or a read of CI's runs.

**Verdict: ready to merge: `claude/route-a-phone-kit-2-fix`, `f84cdae05`** (into `claude/route-a-phone-kit-2`). No blocker,
no major; three minors for the gathering row. Not merged (the row's table line).

## The brief's checks

* **No call of the kit can reach a browser but `BROWSER`.** Every DevTools call is `cdp.py`, four call sites in `run.sh`
  (cost read, package, view, clear), each now passing `$pkg` (`BROWSER` for the browser arm, the app for the others).
  `cdp.main` forwards the socket, reads `/json/version` (waiting up to 30 s) and exits 3 before any page is touched
  unless `Android-Package` is that package. The browser's socket is `wtpacs_kit_devtools_remote`, written into the flags
  file beside the other switches; every `am start` of a browser carries `-p $BROWSER`. No line of the kit names
  `chrome_devtools_remote` any more but the comment saying it is not used. *Measured* (CI, run 52206690095 on
  `fbf3f0ac0`, an API 36 emulator): the only DevTools socket with the browser up is `@wtpacs_kit_devtools_remote`; the
  right package answers, `com.android.chrome` is refused, exit 3 (`dry-run-52206690095/devtools.txt`).
  **Mutants redone**, each fails a test: no refusal; refusal only for `package`; `clear` unchecked; the wait's timeout
  accepting; `read.py`'s `or browser` put back; the browser proof always true. **The brief's mutant at the visit**
  (the package passed changed, so every call answers with the refusal): a browser cost visit built with `result.json`,
  `package.json`, `view.json` and `cleared.json` all holding `{"refused": …}` reads, by `read.visit_row`, `proved` false,
  misses `no fill window`, `not exact`, `arm not proved`: a miss, as the fix claims.
* **The fill's δ recomputed** from the committed rows by hand (burn's `fill.burn` ÷ `gib` against `burn − journal` of
  `processor_per_gib`, same round), *derived*: run 52188828695 known 8.534, seen 7.850, δ 0.684; run 52194751341 known
  5.375, seen 2.217, δ 3.158; run 52206690095 known 5.316, seen 4.035, δ 1.281. Each matches the page and `table.txt`
  (`largest error 1.281`, then "resolved (δ 1.281 against the predicted gap 2.8)").
* **Outcome row 1 cannot follow from a δ over its gap.** The table's first row now needs the fill's δ under 2.8 s a GiB;
  a new row says "not resolved at this size: nothing is proposed" otherwise. `read.py` prints "resolved" only for
  `delta < 2.8`. Mutants (always resolved; the gap +1; δ not divided by GiB) each fail a test. The 2.8 is §Predicted's
  33.7 − 30.9.
* **The amendment** is dated 2026-12-28, says "before any counted run, after a blind review", quotes the old row's
  words, and gives why. No counted (phone) run exists: every run on the page is an emulator dry run.
* **M1, M2.** δ's pairs are keyed by round (`known.keys() & seen.keys()`); the positional `zip` put back fails the
  findings' case. A renderer counts only when its `:<pid>_<n>` is the app's pid in a sample; both the old any-renderer
  rule and an any-host mutant fail the foreign-renderer test. The earlier review's m1 (`abs` dropped survives) is now
  closed too: that mutant fails.
* **Tests**: `read_test.py` 14 OK, `cdp_test.py` 4 OK, on the branch and on a trial merge into
  `claude/route-a-phone-kit-2` at `23c66b3f2`.
* **Nothing else changed.** Files: `cdp.py`, `cdp_test.py`, `read.py`, `read_test.py`, `run.sh`, the workflow, the page,
  the run's rows, the line doc. The workflow's two changes run the fix's checks (its branch as a trigger; the socket and
  refusal step; `cdp_test.py`). The simpler form was looked for: one check at `cdp.main`'s top is the least code that
  covers every call.
* **Merge**: the trial merge into `claude/route-a-phone-kit-2` (`23c66b3f2`, BROWSER-FRAMES) conflicts only in
  `docs/lines/app.md` and `links-on-a-phone.md` §The dry run, each side adding its own lines: both kept resolves them.
  The code merges without conflict and its tests pass.
* **Gate**: `scripts/gate.sh --quick --no-browser` refused at prerequisites here (no built WASM client; building it
  downloads tools), as in the fix row; log `gate.log` in this folder. `comment_budget.sh` passes on the four changed code
  files. CI: `android` and `series` green on `fbf3f0ac0`; `f84cdae05` is docs only.

## Minors (for the gathering row)

* m1. With no counted burn and journal pair in the fill, `read.py` prints no sensitivity and no decision line at all
  (`if not rounds: continue`). The protocol's row 1 still cannot be met, but a printed "not resolved at this size" would
  say so in the table.
* m2. The workflow keeps `claude/route-a-phone-kit-2-fix` as a push trigger after the merge, and its check step names
  `com.android.chrome` (only as the package to refuse, on an emulator that has none).
* m3. Each `cdp.py` call may wait 30 s on a socket that never answers, so a dead web view adds up to about two minutes
  outside the count. Harmless to the figures; the visit's wall time only.

## Fixtures and limits of this review

No run here. Rows read: the three committed dry runs (52188828695, 52194751341, 52206690095), one API 36 emulator, one
round each, 256 MiB a cost visit. No figure is a phone's. Whether a phone's stable Chrome ever holds the kit's socket is
theory (it is opened only by the debug app reading the flags file); M2's foreign renderer is shown by test, not on a phone.

In plain words: the fixes do what they say. The phone test now uses its own private DevTools channel and refuses to
touch any browser except the test one, so your everyday Chrome is safe. It also now checks whether it can see a
difference as small as the one between the two links before it is allowed to say the simpler link is enough. Both
fixes were checked by breaking them on purpose and watching the tests fail. It is ready to merge into the kit branch.
