# LINK-IPHONE-LEAN-REVIEW: findings

I reviewed this blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of the work. I read PR 923,
`claude/link-iphone-lean` at `32e74ddc6`, page `docs/app/evidence/leanest-link-on-the-iphone.md`, against the brief
(LINK-IPHONE-LEAN, plan items 1 to 6) and §Reviews. Reviewed 2026-12-25.

**Verdict: no blocker. Ready to merge: claude/link-iphone-lean, 32e74ddc6.** The row is marked "not merged", so nothing was merged.
I found six minors (m1 to m6). All are about the page's wording or scope, and none changes the verdict L2. By this file's rule
they go to the row that gathers minors, and no fix row is appended.

## What was checked, and how

* **The protocol was pushed before the counted run** (*checked*). `ff71f3559`, `a507aea68`, `b6ecf9e51` and `5e6cabfa5`
  are all ancestors of `d16cf92cb`, and the only file `d16cf92cb` changes after `5e6cabfa5` is `lean.sh` (1 line).
  `gh api actions/runs/51834414809` gives `head_sha d16cf92cb…` and `success`.
* **The rows are what the page says, and every figure recomputes from them** (*checked*). I ran `read.py` on the three
  `ios-lean-*.json` files and `lean_read.py` on `rows.jsonl` from `runs/51834414809/`. Every p50 in both §1 tables matches
  to 0.1 ms, and so do the join's least round trips and drift (0.71/0.87/1.11, 0.74/0.42/2.02), the 4 800 messages
  exact a runtime, and the pieces' p95 of 4.8 to 6.8 s. §2b's table matches, including 428 of 800 exact on 26.4
  (108+110+110+100). Every cell of §3's table matches. So do the derived ranges: a mean wait of 13 to 39 ms while
  scrolling (12.9 to 39.2), a held share of 0.71 to 0.99, and 7 to 34 gaps over 50 ms. The https visit gives
  "Load failed" in all 18 visits with no probe request seen. In the load visit, all 9 visits painted, and their status
  lines show "not exact 0".
* **The WebKit quotes are verbatim** (*checked*). I fetched the source at `d8e21fca1191590f19ad135448892b63e175a221` and
  every quote of S1, S2 (the loader, the nested worker's loader, `SharedWorkerThreadProxy` and `ServiceWorkerThreadProxy`
  `postTaskToLoader`, the `WebProcessPool.cpp` lines), S3 and S6 is present as quoted. The "same site, data store and
  cross-origin mode" gloss matches `WebProcessPool.cpp` 784.
* **The mutants were redone** (*checked*). `frames_test.mjs` and `lean_read_test.py` pass. I made seven mutants and the
  tests caught all seven: in `frames.js`, the header taken at 4 bytes, the body written at 0, and a mismatch called
  exact; in `lean_read.py`, the mean wait without its /2, the held share halved, the >50 count at >=16, and missed asks
  counted in the p50.
* **Nothing outside the brief changed** (*checked*). After the merge `362145138` (`claude/app-trial-no-socket` at
  `63d2333c8`, as the brief asks), the row's own commits touch only `lab/viewer-shell/`, the new workflow, the evidence
  page, `docs/app/README.md` (one row) and `docs/lines/app.md`. The workflow is pushed on its own branch only, has
  `contents: read`, no secret, and actions pinned by commit.
* **The plan is covered.** Items 1 to 4 and 6 were run, and 5 is stated as not done. There were three mutants against
  the two asked, and three iOS 26 runtimes.
* **Scratch merge onto `claude/app-docs-gather`** (`aa62b4f8d`): it merges clean. The largest line doc is
  `docs/lines/client.md` at 12 278 bytes, which is within 12 288, and `app.md` is 6 333. `check_links.py` reports the same
  3 unresolved links as the base (they predate this change). The comment budget passes on the new lab files, and so
  does `check_personal_paths.sh`.
* **Not run.** `scripts/gate.sh --quick --no-browser` stops at its prerequisites: `client/transport/wasm/pkg/transport_wasm_bg.wasm`
  is missing, and its build needs wasm-pack, which this container lacks and the procedure forbids installing. CI's
  gate did not run on `32e74ddc6`, because the PR does not target the release.

## Minors

* **m1 — the viewer's load is attributed beyond what was measured.** §3, the verdict, *What it changes* and the
  plain-prose part all give 13 to 39 ms as the delay "under our viewer's own load" and call it "a problem in our viewer".
  But the same rows give an idle page, with nothing scrolled and nothing received, a mean wait of 5.9 to 32.8 ms. In two of
  the nine runtime-rounds, the idle wait is larger than a scroll phase's (26.4 round 1: idle 32.8 against wheel 13.3; 26.5
  round 3: idle 31.3 against wheel 12.9 and slider 14.1). Only the held share separates the phases cleanly (idle ≤ 0.68,
  scrolling ≥ 0.71). There was no empty page to compare against, so what holds the thread could be the viewer, WebKit or
  the simulator. Proposed fix: put the idle mean wait beside the scrolling one, and say "the viewer's page on these
  simulators" until VIEWER-SCROLL-HOLD-FIX's empty-page control assigns the cause. That control is already that row's
  first step.
* **m2 — the load visit is a scroll, not a fill.** The viewer received only 2 to 20 frames in a whole visit (its status
  lines), so §3 measures scrolling over a series that is mostly not arriving, not a scroll during a fill. The counts
  belong in §3, and the scope should say that a fill's own main-thread work is not in it.
* **m3 — §1 does not state the clock's resolution.** Our worker's clock ticks in whole milliseconds: all 4 800 arrivals a runtime
  are integers (the page is not isolated). The idle gesture p50s (0.9 to 1.8 ms) are at that resolution. The held − idle
  differences (≥ 18 ms) and the 10 ms rule are not affected.
* **m4 — "quickest at idle" for one response a frame holds only for frames sent apart.** In `Channels.swift`,
  `scheme-each` stamps the send when it queues the frame and answers the request that is already waiting. With the
  protocol's 70 ms gap, the worker's next `/channels/next` is always waiting, so the request turnaround P6 predicted
  never enters the latency. A fill sends frames back to back, and there each frame would pay that turnaround. Proposed
  fix: say this beside the P6 refutation and beside the advice "worth its trial".
* **m5 — what refuses the shared worker on the app's scheme is not recorded.** The shared worker raises "Script
  error." and never answers. Its `side.js` is the same file the nested worker loads, and no log shows whether the app
  ever saw a request for it from the shared worker, so it is unknown whether WebKit refused the load before it reached
  the app or the script failed. The behaviour stands. The cause should be marked not read, or the app's request log for
  `side.js` kept.
* **m6 — two small wordings.** First, "the certificate trusted in each" (§2): 5 of the 18 https visits have
  `trust: null`, meaning the app's trust callback did not fire (a reused connection, *theory*). The pages did load over
  https, so the claim should read "each page loaded over https; the app's trust check ran in 13 of 18". Second, P1's
  "+18.6 to +40.2" includes `scheme-worker`, which is P1's reference. The three shapes P1 names give +19.2 to +40.2.

## For the owner, in plain words

The work checks out. The rows say what the page says, every number on the page comes out of them again, the WebKit
code is quoted exactly, and the tests catch broken code. Its conclusion stands on these simulators: on iOS, every way
we tried to hand frames from the app to the page's worker goes through the page's main thread, and so does the
browser's own WebTransport. The scheme we already have is as good as any of them. One thing is overstated: the page
says our viewer's scrolling delays a frame by 13 to 39 ms on average. But the same page with nothing happening on screen
already delays it by 6 to 33 ms, so how much of that is our viewer, and how much is the simulator, is not yet known. The
row queued to fix the viewer starts by measuring exactly that. Nothing here asks a decision of you.
