# VALDI-TRIAL-FIX-REVIEW: findings

Blind review of `claude/valdi-trial` at `2a7f9109d` (draft PR 1040 into `claude/valdi-our-view`), the fix
`e6620ed15..2a7f9109d`, against `docs/queue/VALDI-TRIAL-REVIEW/findings.md`, 2026-12-27, by a session that wrote none of
it. Not merged (the row's brief). Fixtures as the trial's: one Android 16 emulator (SwiftShader Vulkan) and one iOS 26.5
simulator on GitHub's runners, behaviour only; Valdi main at `2b02652b8`.

## Each finding

| finding | how checked | closed? |
| --- | --- | --- |
| M1 | `routes-wide-search.md` §7 item 4 read: the old claim kept, dated *corrected 2026-12-27, refuted by the trial*, the refutation and the corrected claim (CommonJS and ES2019), as `docs/adr/disk-access.md` §2; the trial paragraph names the run, Valdi main `2b02652b8`, not `1.0.0`; §Fixtures and limits says *were theory here*, then run. `routes-by-channel.md` l. 46 and l. 176: one clause each, linked | **yes**; see n1 |
| m1 | `gh api …/commits/e14b8a8a3`: 21:31:40Z; run 52011607670 created 21:31:26Z; 52000521707 19:57:17Z; both failed. The page now says exactly that | yes |
| m2 | `planner.rs` `keep` writes `$HOME/Documents/planner.txt`; `App.tsx` calls it after the line, catching its throw; `ios/planner.sh` copies it from `simctl get_app_container … data` and greps it. Run 52056553054 (`2fbb40bb4`, push, `valdi-app.yml`): `success`, both jobs, every step `success`, "The planner's check" green on iOS. Its artifacts downloaded: every committed file byte-identical, `.rgba` hashes equal `rgba.sha256`. `planner.txt` reads "Rust want 16,17,15,18,14,19; …" (nearest first, later first at a tie: the formula). Mutant: a "failed: …" line fails the grep (exit 1), the real file passes | yes |
| m3 | `modules/valdi_trial/src/` holds `App.tsx` only; no reference to the removed file left | yes |
| m4 | *theory* on both `viewFactory` sentences (§Results, §For the owner), with "no run made one" / "not tried" | yes |
| m5 | `docs/lines/app.md`: 44 to 86 min, PR 1040 | yes |
| m6 | `verdict.mjs` picks `paint-<attaches>-<last slice>.rgba`, `attaches` counted as `attached` + `attach failed` rows, as `core/src/lib.rs` numbers its files. Old (`e6620ed15`) and new run on the **real artifacts** of all four runs, both systems (8 sets): output byte-identical each time, and equal to the committed `verdict.jsonl` in 7 of 8 (the eighth, 52011607670 iOS, is that run's own file from the `verdict.mjs` of its commit, placement since fixed, as the page's table says). Mutant `surface = 1`: the screen check loses its kept paint on 52027598062 Android and 52056553054 iOS ("no screenshot, kept paint or placement") | yes; see n2 |

**The new section on run 52056553054, recomputed from its `rows.jsonl`:** Android 28 `slice applied`, 26 slices painted,
last 31, 13 kept, 8 touch rows all on `ThreadId(1)`; iOS 32, 30, 31, 13, 2 on `ThreadId(1)`; `orientation refused`
"BSActionErrorDomain error 2", then `resized` 900 × 900; 14 of 14 `count` 0 on iOS's verdict; build 3 906 / 3 692 s, Cargo
92 / 134 s from `build.txt`. All as the page. The rotation refusal is reported with "cause not read", inside the verdict's scope.

**Nothing else changed:** the diff's 28 files are the three pages, the line doc, the run's rows, `ios/planner.sh`, the
planner module's `planner.rs` and `Planner.d.ts`, `planner_check/src/App.tsx`, `verdict.mjs` and the removed copy; no change to the
verdict, no other run.

**Gate:** `scripts/gate.sh --quick --no-browser --brief` stops at prerequisites (the WASM client is not built in this
container; `gate.log` here), as on the fix. By hand, on the branch merged `--no-ff` onto `claude/valdi-our-view` in a
scratch tree (the base is an ancestor): comment budget ok; line docs within 12 288 bytes (`app.md` 10 633); `check_links.py`
3 unresolved, the same 3 as the base. CI's gate did not run (no PR into `claude/release-v0`). The planner's Rust module is
built by Valdi's Bazel only; its build here is CI's run above.

## Findings

**No blocker, no major.** Two minors, wording only (§Rules of this file: a minor, gathered at the end, no fix row):

* **n1** The corrected item 4 (`routes-wide-search.md` l. 374–376) says "in run 52011607670 Valdi's minifier refused
  `client/view/store.js` made CommonJS, "Unexpected character '#'" and then "Unexpected token: punc (.)"". The run's
  `bazel.log` on both systems holds only "punc (.)"; "Unexpected character '#'" is run 52000521707's (Android,
  `planner_check/src/store.js: Minify error`). The trial page's l. 135 ("Run 52011607670: … first '#', then …") carries
  the same conflation from before the fix. The refutation and the corrected claim stand; the run numbers should read
  "runs 52000521707 and 52011607670".
* **n2** (nit) `core/src/android.rs` notes `attach failed` "the surface has no window" without sending `Attach`, so
  `attaches` is not counted there while `verdict.mjs` counts the row: the screen check would look for a surface number one
  too high and report "no … kept paint" (it fails closed, never a false pass). No run has such a row. Also
  `Planner.d.ts` says `keep` "throws where there is no such folder"; on Android it throws for no `HOME`.

## Ends with

Ready to merge: `claude/valdi-trial`, `2a7f9109d` (into `claude/valdi-our-view`, not merged here).

## For the owner, in plain words

The fix does what the review asked. The older research page now says, in place, that our JavaScript has to be converted
to an older dialect for Valdi and that the trial has since run; the iPhone's second check now passes in CI because it
reads its answer from a file the app writes, and I downloaded that run's own outputs and found them identical to what was
committed. The checking script's change gives exactly the same answers on every run we have. Two small wording slips
remain (one error message is credited to the wrong run), which can ride along with the next tidy-up. The verdict is
unchanged: Valdi stays as a way to write the screens once.
