# Review of WIDER-AND-WHOLE-REMOVAL-DRAFT

Written 2026-12-30 by WIDER-AND-WHOLE-REMOVAL-DRAFT-REVIEW, blind: this session (j2ZU1yzD) wrote none of PR 1102 or
its page (by YKDaCQCV). Reviewed: `claude/wider-and-whole-removal` `88cd87ac9` (5 commits on `claude/release-v0`
`8f4e57e66`, draft PR 1102, still draft) and `docs/queue/WIDER-AND-WHOLE-REMOVAL-DRAFT/page.md`, against the brief in
`docs/queue-list-2026-12-30.md` and §Reviews of `docs/queue-measure-2026-12-22.md`. Labels: **rerun** (run here),
**read** (in code), **recounted** (from `git diff --numstat`). Not merged; nothing pushed to the branch.

**Verdict: holds.** No blocker. Four minors (m1 to m4) are below; none needs its own row (see *Action*).

## What was checked

1. **Removal complete (read).** I grepped the branch for every removed name: `keepMs`, `keepOrder`, `unkept`,
   `keepStopped`, `refetched`, `serveKeep`, `keptAhead`, `keepAhead`, `unkeep`, `uncached()`, `goodput`, `decodeFirst`,
   `askedDecoded`, `#owedDecoded`, `cachedAhead`, `room()`, `wider` and `whole-series`. None is left in `client/`,
   `server/src`, `common/` or the lab tools that run on today's tree, apart from words that mean something else: the
   telemetry choice's `"keep"`, `"wider"` for a frame's width, the fill of the whole series, and `"uncached"`, which
   `read()` still sends. The server has no keep code of its own (`server/src`, `common/`: no match). The
   unchanged lab harnesses are pinned to earlier trees, as the page says.
2. **Nothing else changed in behaviour (read).** `setWant`, `isQuiet` (`wanted.size === 0` is the old "every wanted
   frame is a keep frame" once no record has that priority), `fail`, `landed`, the decode-failure path (`replace`,
   then `fail`, as before whenever `keepMs` was 0), the store's `want`/`#forget`, the controller's `want()`/`#order()`
   (the level series' want is unchanged: its old `decodeFirst` was the whole want), the consumer and telemetry. The
   only edits beyond the keep part are three comments cut to meet the budget (one is `arrival()`'s doc line), as the
   page says.
3. **Claims rerun.** On `88cd87ac9`, node 22, this container: the gate's 30 client unit test files, all exit 0;
   `cargo test --lib reports`, 12 passed; `scripts/comment_budget.sh`, ok. CI on PR 1102 at `88cd87ac9`: run
   52843922110 `gate` success, with gate (product, lab, native), deploy and parts green (read through the API). Not
   rerun here: `crafted.mjs`, the browser steps and the WASM prerequisite, which CI covers.
4. **Mutants (rerun), on what stays.** All five were caught: the controller's `#order()` without its decoded-count
   slice (on demand's one frame): `controller.test.mjs` hangs and times out at 300 s, so it is caught by the timeout,
   not by an assertion. `isQuiet` without `wanted.size === 0`: `downloader.test.mjs` fails. The store's want holding
   one frame: `controller.test.mjs` fails. `setWant` without `wholeGroups`: `downloader.test.mjs` fails. The consumer
   not counting `cached.frames`: `consumer.test.mjs` fails.
5. **The count (recounted).** Client product: 11 files, −151 / +50. Tests: −268 / +32. That total includes
   `reports.rs`'s 2 product lines; without them, `*.test.mjs` is −262 / +26 and `reports.rs`'s tests are −4 / +4. Page
   checks: −11 / +9. Lab: −37 / +18. Docs: 6 files, −26 / +26. All match §2. Two wordings differ by scope only: the
   table's 266 / 30 counts the tests with `reports.rs`'s, and item 5's 262 / 26 counts `*.test.mjs` alone.
6. **§3 (read, spot-checked).** `36a13101a` is on `claude/ordered-list` (tip now `e1092c3a2c`). `listed()` excludes
   `cfg.keepMs > 0` and needs `cfg.list === true`: the list is off by default. `planner.rs` holds `Command::Fill`,
   `EndStream`, `struct Fill`, `fill_step` and `fill_range`, and `common/fod` exists. The ≈ 75 server lines are
   plausible; they are labelled estimated, and I did not recount them.
7. **§4 (read).** Every figure is in `docs/queue/WIDER-AND-WHOLE-WORTH/page.md` as quoted: 960, 364, 1 244, 772 → 1 060,
   2 043 → 3 558, +80 to +98, ×3.5, ×4.6, 0.19 s, W 15.

## Minors

* **m1. A test of a behaviour that stays went with the keep tests (read).** Test K8 (`aKeptFrameInAGroupThatFailsItsDecodeFails`)
  checked that in groups of 4, a frame read from the cache past its keyframe whose decode fails is decoded once more
  from its keyframe, both read from the cache and never asked of the wire, and that a second failure is final. That
  path (`spawn`'s `replace` with `regrouped`) also runs under *nearby*, on a second visit that reads frames from disk.
  No test left on the branch covers it: Test 3 covers a lost decoder, and the mid-group tests from line 589 on cover
  frames from the wire. The page's list of tests that cover what stays does not say this. Fix, if the removal is
  ever built to merge: K8 on a *nearby* world with the cache already filled, about 15 lines, mutated.
* **m2. Two current-design pointers still name removed code (read).** `docs/client/design.md:160` still names
  `#keepAhead`'s `budget < n`. `docs/adr/stream-shape.md:335` still has the row "the keep part's horizon
  (`serveKeep`)". `docs/surface-census/` still lists `keepMs` and `decodeFirst`, but it is a dated census, so that is
  acceptable.
* **m3. A simpler form was not taken (read).** `toCache` now has one caller (`keep()`), so it could be inlined; this
  is a nit. `store.js`'s `#order`, which is written and never read, is already noted on the page.
* **m4. Mutant 1 is caught only by a hang (rerun).** `controller.test.mjs` never ends when on demand stops slicing its
  order, so the test is caught by the 300 s timeout and not by an assertion. This predates the branch and is not the
  removal's doing.

## Action

None of m1 to m4 is a defect that a reader, the server or the network pays for today. The branch is a draft that will
never be merged: it exists so the owner can read the diff, and editing it would not change that diff's figures. If
the owner chooses removal, the row that builds it to merge takes m1 and m2. That is about 15 test lines and 2 doc
lines, which leaves the count within its rounding. No fix row is appended.

## In plain words, for the owner

I checked the removal draft without having written any of it. It does what it says. Both settings are gone, and so is
everything that existed only for them. I searched for every name it removed and found none still used.

The two settings that remain behave as before. Every client unit test passes, the server's report tests pass, and CI
ran the whole gate green on the draft. I broke five things on purpose in the code that stays, and the tests caught
all five.

The line counts are right: about 100 product lines removed on the page's side, 240 test lines, and almost nothing on
the server.

Two small things are worth knowing:

* One deleted test also checked something that stays: how a damaged frame read back from the device's storage is
  recovered.
* Two design notes still name code that is gone.

Neither matters unless you decide to remove the settings for real. In that case, the change that is merged should
carry both fixes.

The decision is still yours, on PR 1102.
