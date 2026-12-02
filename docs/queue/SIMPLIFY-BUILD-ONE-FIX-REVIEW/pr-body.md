<!-- PR 462's body §Re-review. This session was refused the edit of the PR's body; the section belongs appended to it. -->

## Re-review (SIMPLIFY-BUILD-ONE-FIX-REVIEW, 2026-12-02)

Brief: `claude/work-ledger:docs/queue-2026-11-30.md` §SIMPLIFY-BUILD-ONE-FIX-REVIEW. A session that wrote neither this PR nor its fix. Read: `fb829a5ad` merged `--no-ff` into `claude/eval-release` `86f19817d` (the tip, unmoved since the fix; the merge is clean). **No blocker. Merged by the week's rule.**

### B1, closed
* On the merged tree, `git grep -nE '\babs\b' client/` finds only `Math.abs` and one Rust `.abs()` in `client/native`: no `abs()` call is left. The cache's read (`fromCache`, `read`) and every other stamp in `downloader.js` use `now()`.
* The gate's cache rig passes on the merged tree (below): `client/viewer/run_check.sh`'s step *the downloader's cache across tabs, both views*. The fix's mutant (`cacheRead = abs()` fails that check) was not run again here.

### B2, closed
I read the fix's rows again with its own `read.py` (per-round paired ratio, geometric mean, 95 % bootstrap, 10 000 draws, seed 1). The numbers are *derived* from the *measured* rows. Only `rows-inline.jsonl` ran the final tip `bbb9de479` (decoder with its own `now`). It has 120 rounds a cell and no missing rows. Its numbers match the PR's table exactly:

| cell (B = the final tip, A = `claude/eval-release` `86f19817d`) | ratio B/A |
| --- | --- |
| page fill | 1.017 [0.991, 1.043] |
| worker fill | 1.010 [0.986, 1.033] |
| first picture, page | 1.028 [0.992, 1.064] |
| first picture, worker | 1.007 [0.975, 1.040] |
| A/A page fill / first picture | 0.998 [0.972, 1.024] / 0.985 [0.956, 1.017] |

Every interval includes 1, so no cell is a slowdown. `rows.jsonl` is the import version that was left behind (`03a48bba2`): there, worker first picture is 1.029 [1.001, 1.059]. It was read only to confirm the reason the decoder keeps its own `now`.

### Gate on the merged tree
`scripts/gate.sh` (full) on the local merge of `fb829a5ad` into `86f19817d` returned **GATE OK in 811 s**. That includes the decoders rebuilt from their pins in docker (164 s, the committed bytes) and the three absence checks. Skipped, each by name: the native painter and the native window (they need Mesa lavapipe), the stacks end to end (they need fetched data), the viewer's cross-codec arm and Firefox, and nginx's `check_equivalence.sh`. The first run failed at `settle-check.mjs`, and the cause was this container, not the diff: I had installed playwright 1.56.1 globally, and its headless shell is not installed. The second run used the container's preinstalled playwright (Chromium 1243) and passed. Log: `claude/work-ledger:docs/queue/SIMPLIFY-BUILD-ONE-FIX-REVIEW/gate.txt`.

### Minors (none blocks)
* **The PR's claim that "in the page view, the code that runs is the tip's" is not quite exact** (*derived*, from the diff). `paint-worker.js` now imports `../view/clock.js`. In the page view the painter runs as its own module worker (`painter.js`, `new Worker(…, { type: "module" })`). So that worker fetches one more module before it starts: the same mechanism that the fix took out of the decoder. The page's first picture reads 1.028 [0.992, 1.064], which is inside the noise but leans the same way. This should not change the code. PR 466 (SIMPLIFY-BUILD-VIEW, open) removes the page's `Painter`. After that, `paint-worker.js` is imported only by the view worker, which has already loaded `clock.js`. The sentence about the page view's fill being the rig's floor should be read with this in mind.
* `client/view/view-worker.test.mjs` places its `import { now }` after a statement. ES modules hoist imports, so it works, but it reads out of order. It is a test file and outside the comment budget.

### Fixtures and limits
The timing is the fix's own, read again here and not re-run. It used one series of 200 copies of the contract's 160 × 160 16-bit HTJ2K frame, over loopback, in headless Chromium 1243 on SwiftShader, in one 4-vCPU cloud container. There is no DBT volume, AV1 series, real link, Firefox or phone. The gate ran in a separate 4-vCPU container on the merged tree. `demo-series.sh` was not run on DBT here, so the cut series' unchanged bytes are still *derived*.

### In plain words
The two problems the first review found are fixed. Nothing in the client still calls the old clock name, so frames read back from the cache work. The project's whole check suite passes on the release with this change merged in, including the step that reads frames back from the cache across tabs. On speed, the fix ran 120 rounds per measurement against today's release, in clean separate copies. I re-read those rounds: no measurement is slower beyond what this test machine can resolve. One small inaccuracy remains, and it is harmless. In the page view, the painter now loads the shared clock file too. That view is being removed by another PR, so this needs no change. The PR is merged into `claude/eval-release`. Owner decisions: none.
