# VALDI-OUR-VIEW-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/valdi-our-view` 321383814 (draft PR 878 into
`claude/channels-joined`) against `docs/queue/VALDI-OUR-VIEW-REVIEW/findings.md`, 2026-12-25. Every quote the fix adds was
re-opened in a clone of Snapchat/Valdi at `2b02652b8f5c` (committed 2026-12-25) with `sed -n` and `git grep`.

**Verdict: ready to merge: `claude/valdi-our-view`, 321383814** (not merged, by the row). No blocker, no major; one new minor.
The verdict of §7 is unchanged: Valdi stands, to a trial of behaviour.

## Each finding, against the source

* **B1 closed.** Item 4 now says the planner's `.js` files load as JavaScript once their module syntax is CommonJS, with the
  wrong claim and its refutation kept in place. Read at the commit: `valdi_compiled.bzl:244` is
  `allow_files = [".js", ".ts", ".tsx", ".json", ".bin"],`; `IdentifyItemsProcessor.swift:57–58` maps
  `case FileExtensions.javascript:` to `.javaScript(JavaScriptFile(...))`; `Init.js:44` is
  `valdiGlobalThis.Long = instance.load('valdi_core/src/Long', true);`; `Long.js:1` is `module.exports = Long;`;
  `JavaScriptUtils.cpp:808` holds `"(function(require, module, exports) { "`. The syntax point is labelled *theory*. The
  owner paragraph says "a mechanical change, not a rewrite". The trial adds one converted planner module on both phones.
  `routes-by-channel.md` carries no planner cost (`git grep`), so it needed no change; `docs/lines/app.md` carries none either.
* **M1 closed.** The wrong sentence is kept and corrected. `git grep -ln "hitTest:(CGPoint)"` gives 11 files, 10 of them
  `.m`/`.mm`: the page's "ten implementation files". `SCValdiView.m:40–45` calls `[super hitTest:point withEvent:event]`
  unless `self.valdiHitTest != nil`. `UIView+ValdiBase.m:127` calls `SCValdiCallHitTestActionWithUIEventAndView(customHitTest, …)`.
  The trial states "no custom hit test on any element above it".
* **M2 closed.** `SCValdiSurfacePresenterView.m:12–24`: `SCValdiMetalSurfaceView`'s `+layerClass` returns `[CAMetalLayer class]`.
  `SCValdiAnimatedContentView.mm:35` allocates `SCSnapDrawingAnimatedImageView`. Its header, l. 11, makes it an
  `SCSnapDrawingUIView`. `SCSnapDrawingUIView.mm:18–28, 59` imports the presenter and `CAMetalLayer` and builds an
  `IOSSurfacePresenterManager`. The label is now *source*. The owner paragraph now says "on both phones".
* **m1 closed.** `ViewRef.kt:98–109`: `if (animating || view.parent == null)` then `measure`/`layout`, else `view.requestLayout()`.
* **m2 closed.** `SCValdiViewTransaction.mm:264` is `allowRecycling = NO;` (263 is the `if`). `build-and-size.md:10` is the disk row.
* **m3 closed.** `ValdiViewLoaderManager.kt:463` opens `shouldUseSnapDrawingRenderBackend`. `ValdiRootView.kt:362` reads
  `snapDrawingContainerView`. The page names the default backend in items 1 and 2, and so does the trial.
* **m4 closed.** `git tag`: seven betas, `beta-0.0.1` on 2025-11-08, five from `beta-0.0.3` on 2026-02-17.

## Nothing else changed

`git diff 9fbdf695a 321383814` touches only `routes-wide-search.md` (hunks at l. 309, 323, 356, 378, all inside §7, and
l. 407, the owner paragraph the brief names) and `docs/lines/app.md` (one entry). Every hunk serves a finding. No other
claim of §7 moved.

## Minor (new, a doc's wording: no fix row, per §Rules of this file)

* **n1.** Item 4 cites `valdi_core/BUILD.bazel:32` for `"src/**/*.js"`. At the commit, that path names a different file
  at the repository's root. The glob is in `src/valdi_modules/src/valdi/valdi_core/BUILD.bazel`, at l. 31 (l. 30 is `srcs = glob([`),
  as the findings had it. For the row that gathers minors.

Simpler form looked for: none. The corrections are in place, at the length the findings ask.

## Checks run

On a scratch merge of 321383814 onto `claude/channels-joined` (`--no-ff`, no conflict):
* the gate's line-doc size step: `docs/lines/app.md` is 9 765 bytes, under 12 288;
* `scripts/check_links.py`: 3 unresolved links (`docs/av1/queue.md:180`, `docs/cloud-queue.md:9`, `:230`), the same 3 on
  `claude/channels-joined` without the branch, so they predate this change;
* `check_links_test.py` OK; `comment_budget.sh` passes.

The rest of `scripts/gate.sh` was not run: the change is docs only. CI did not run: no PR into `claude/release-v0` exists for this branch.

Fixtures and limits: one source tree at the named commit, read by `sed` and `git grep`. No build, device, simulator or
emulator. B1's syntax point stays *theory* until the trial loads a converted module. Valdi's issue tracker is still unread.
