# VALDI-TRIAL-REVIEW: findings

Blind review of `claude/valdi-trial` at `e6620ed15` (draft PR 1040 into `claude/valdi-our-view`), 2026-12-27, by a
session that wrote none of it. Not merged (the row's brief). Fixtures as the trial's: one Android 16 emulator
(SwiftShader Vulkan) and one iOS 26.5 simulator on GitHub's runners, behaviour only; Valdi main at `2b02652b8`.

## What was checked, and how

| question | how | result |
| --- | --- | --- |
| Is the picture drawn by a copy rather than by our surface? (the brief's own question) | read `core/src/lib.rs` `draw`: the kept bytes are `Painter::read` of the swapchain texture just drawn, copied before `present`; `config.usage` gets `COPY_SRC` from the surface's caps; `SCValdiTrialView.m` and `PainterView.kt` have no image, bitmap or canvas path; the screenshots are the system's (`simctl io … screenshot`, `adb exec-out screencap`) | **no copy.** Every kept row of all three runs says `"from":"surface"`; the system screenshot after Add, cropped at the view's own reported origin, equals `paintReference` directly (not only the kept paint) with 0 bytes differing on Android (788 × 788 at 146,676 of 1080 × 2400) and iOS (900 × 900 at 153,624 of 1206 × 2622, runs 52019318288 and 52027598062), while the row just above the rectangle differs (2 364 and 2 700 bytes): the match is the painter's rectangle, not a uniform screen |
| Read-backs recomputed from the rows | the `.rgba` files are not committed; their `rgba.sha256` are. For each kept row, `paintReference(frame(slice), display, w, h, 1)` from `client/paint/reference.js` hashed and compared | 65 of 65 hashes equal the reference (runs 1–3, both systems: 12+2, 1+13, 13+13), matching every `read-back` row of the page. Mutant (slice step 127 for 128 in the recompute): every slice but 0 fails |
| Committed rows are the run's | artifacts of run 52027598062 downloaded; `trial/rows.jsonl`, `4-added.png`, `verdict.jsonl`, `steps.txt`, `planner.png` compared byte for byte; `sha256sum *.rgba` against `rgba.sha256` | identical on both systems. The iOS `planner.png` is byte-identical between runs 52019318288 and 52027598062: genuine (the artifact's own file; the screen has no status bar) |
| Slider, touch, leave and return, threads | counts recomputed from `rows.jsonl` by a script of this review | as the page: Android 33 applied, 31 slices, last 31, 6 touch rows on main; iOS 20, 18, 31, 2; `orientation asked` rows carry `"context":"android.app.Application"`, `"activity":false`; the JavaScript thread of a slider touch from `script.log` (tid 3018 ≠ main 2974) |
| Build cost | line counts by `git ls-files … | xargs wc -l`; minutes from the jobs' step times | 1 496 lines of ours reproduced category by category; Bazel step 86.5 min Android / 65.1 min iOS in the last run against `build.txt`'s 5 184 / 3 873 s (inner timing); 44–86 min holds |
| Protocol before the first counted run | commit times against the runs' `created_at` (`gh api …/actions/runs`) | protocol `e5a6bd1b4` 18:32:48, first run 18:33:48 (cancelled), first finished run 18:41: holds. The planner amendment: see m1 |
| Code test, mutated | `cargo test -p valdi-trial-core` in `lab/`; `i * 127` for `i * 128` in `series.rs` | passes; the mutant fails `samples_follow_the_formula_verdict_uses` |
| Workflow per §Rules of this file | read `.github/workflows/valdi-app.yml` | push to `claude/valdi-trial` only, `contents: read`, every action pinned by commit, no secret |
| Nothing outside the brief | diff against the base | `lab/valdi-app/`, the workflow, the evidence page and rows, `docs/lines/app.md`, and `lab/Cargo.toml`/`Cargo.lock` (the crate as a workspace member; `jni` and its deps) |
| Gate | `scripts/gate.sh --quick --no-browser --brief` | stops at prerequisites (`transport_wasm_bg.wasm` unbuilt in this container), as the trial's did: `gate.log` here. By hand: comment budget ok; line docs within 12 288 bytes (`app.md` 10 364; the base is an ancestor, so the merge is the branch); `check_links.py` 3 unresolved, the same 3 as the base. CI's gate did not run (no PR into `claude/release-v0`) |

## Findings

**No blocker.**

**M1 (major): the claims the trial ran or refuted are left standing where they live.** `CLAUDE.md` §Docs: "A retracted
claim is corrected in place". The page says its run "refutes `routes-wide-search.md` §7 item 4 for that file", but on the
branch `docs/app/evidence/routes-wide-search.md` still reads, unchanged, "**Our planner's `.js` files load as JavaScript
once their module syntax is CommonJS**" (l. 371–372), "**The trial, its smallest form** (*specified, not run*…) Valdi
`1.0.0`'s `helloworld`" (l. 398), and "the converted planner's load are *theory* until the trial" (§Fixtures and limits);
`docs/app/evidence/routes-by-channel.md` l. 46 still says "a GPU surface in it read, not run (*WS* §7)" and l. 176 "a Metal
or Surface view in a Valdi `<custom-view>` is read next". A reader of either page gets the pre-trial claim. Fix: item 4
corrected in place as `docs/adr/disk-access.md` §2 does (the claim, what refuted it: run 52011607670's minifier errors,
the corrected claim: CommonJS and lowered to ES2019); the trial paragraph and the limits marked run, with the link and
what changed (Valdi main, not `1.0.0`, for `valdi_rust_module`); `routes-by-channel.md`'s row and l. 176 to the trial's
result in one clause each.

**Minors** (none blocks; they ride on the fix row):

* **m1** The page says the planner's check was "*added 2026-12-26 21:40 UTC, before its first counted run*". Its commit
  `e14b8a8a3` is 21:31:40, 14 s after run 52011607670 was asked (21:31:26, at `375074328`, which already built the
  planner's app, as did 52000521707 at 19:57). No run returned the planner's line before it (both failed to build it,
  a fact independent of the pass line), so nothing counted depends on it; the date and "before its first counted run"
  should say exactly that.
* **m2** Run 52027598062's iOS job ends red at its own "The planner's check" step (`grep -q "Rust want"` on a log stream
  that never catches the line), as did 52019318288's; the page counts the check passed from the screenshot without
  saying the workflow fails it. Either write the line to the app's files as the painter's rows are, and read it with
  `simctl get_app_container`, or say in §Results that the step's red is the log stream, not the check.
* **m3** `lab/valdi-app/modules/valdi_trial/src/store.js` (131 lines) is a stale CommonJS copy of `client/view/store.js`,
  still with `#private` and `?.`, outside every Bazel glob (that module takes `.ts`/`.tsx` only): dead, and a copy of
  product code that will drift. Remove it.
* **m4** "which a different way of creating the view would fix" (§For the owner) and "has to be made by a `viewFactory`"
  (§Results) are *theory*, unlabelled: no run made the view by a factory. With it, Android's rotation (the case where
  the activity is recreated, which §7 names as the refutation "black after a rotation") is the arm below its best;
  the verdict's scope already says rotation is shown on iOS only.
* **m5** `docs/lines/app.md` gives "Bazel 44 to 70 min" where the page measures 44 to 86, and names no PR ("a draft PR
  into it": PR 1040).
* **m6** (nit) `verdict.mjs`'s screen check says "on the latest surface" but picks the latest kept paint of the slice on
  any surface; harmless here (the same slice paints the same bytes), wrong if a later surface kept nothing.

## Ends with

Fix rows: VALDI-TRIAL-FIX (M1; m1 to m6) on `claude/valdi-trial`, PR 1040 updated, and VALDI-TRIAL-FIX-REVIEW, appended
to `docs/queue-measure-2026-12-22.md`.

## For the owner, in plain words

The Valdi trial holds up. The worry this review was asked to check, that the picture we compared might have been a copy
rather than what our painter drew on the phone's own surface, does not stand: the bytes compared are read straight from
the surface our painter drew into, and the system's own screenshot of the screen matches the reference picture exactly
at the painter's spot and nowhere else. Every number on the page recomputes from the committed rows. What needs fixing
is bookkeeping: the earlier research page still states, as if untested, two things the trial has now settled (one of
them proven wrong: our JavaScript needs converting to an older dialect, not just repackaging), plus a few small
corrections. One more round fixes those; the verdict, that Valdi stays as a way to write the screens once, is not in
question.
