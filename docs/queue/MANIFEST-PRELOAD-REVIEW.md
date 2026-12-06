state: done
started: 2026-12-06 15:10 UTC
heartbeat: 2026-12-06 15:39 UTC
by: Mk1YmD3u
outputs: findings here and in PR 504's body (claude/manifest-preload 8494f57e6, unchanged by this review); two runs' rows in docs/queue/MANIFEST-PRELOAD-REVIEW/ (this branch) with the harness's one-line change as stale.patch; no blocker; nothing merged: claude/manifest-preload goes to RELEASE-V0-GATHER
## Resume
Done 2026-12-06 15:39 UTC. Nothing to resume. Two documentation corrections (m1, m2 below) are for whoever carries the branch into RELEASE-V0-GATHER; no fix row appended (no blocker).
## Review (blind to the code's verdict only in part: the status file's result was read before the code; the code, rows and runs were checked independently)

**Read**: `git diff 972b5fe3b..8494f57e6`; `client/decode/wasm-glue.js` `manifest()` (a plain `fetch()`: mode cors, credentials same-origin, which `crossorigin` = anonymous matches); `client/viewer/viewer.js` (`builds` at the top, `startOf`, `dialEarly`, `delivered`); `client/viewer/head.js`; `pair.js` `deliveryOf`.

**§2's round-trip count against the code.** A dialling link: the dial (`dialEarly`) waits for `lab` (head.js; no fetch without lab parameters, the lab hook's `levers.js` with them), `startOf` -> `builds.dav1d` -> the manifest, and `lab.started`; nothing else. Any other link with the default delivery (`view`, `deliveryOf` -> null): the metadata (head.js, 1->2) and the manifest; so §2 holds for both. **m1 (minor, theory, not measured)**: a link with `?delivery=exact` or `level` also fetches its delivery's metadata and transport file once the served metadata lands (`delivered`, 2->3), beside today's manifest (2->3): there the preload saves nothing (a tie, *derived*). §2's row "any other link" and client/README.md's "a round trip off a direct open" should say "with the default delivery".

**The mutant's miss, explained and re-run.** *Derived*: with no Cache-Control the manifest gets a heuristic lifetime of a tenth of (Date - Last-Modified); aged two hours that is about 12 min, so the unmatched preload's cached copy is fresh when `fetch()` asks. Aged seconds is not enough to make it stale (a few seconds' age still gives a lifetime longer than the one or two round trips between the preload and the `fetch()`, and the age grows during a run), so the manifest's mtime was set a day ahead in both arms (`stale.patch`: a Last-Modified after the Date gives no heuristic lifetime, so every use revalidates). The rest of the cell exactly as run 1, same container shape (4 cores, relay on core 3, Chromium on 0-2, nothing else running), `8494f57e6`, 2026-12-06 15:27-15:37 UTC, 8 rounds each:

| run | visit | milestone | slope today | slope arm | paired at 40 ms | at 80 / 160 ms |
| --- | --- | --- | --- | --- | --- | --- |
| STALE MUTANT (no crossorigin) | cold | the dial | 3.00 | 2.90 | -14.0 ms, 3 of 7 | -3.6 / -1.4, 3 of 7 each |
| | cold | frame 0 painted | 8.97 | 8.92 | -9.5, 3 of 7 | -1.3 / +9.9 |
| | second | the dial | 1.98 | 2.97 | -17.8, 0 of 7 | -41.0 / -134.1, 0 of 7 |
| | second | frame 0 painted | 6.17 | 7.24 | -23.9, 0 of 7 | -26.4 / -140.5, 0 of 7 |
| STALE (the PR's line) | cold | the dial | 3.00 | 1.95 | +58.2, 8 of 8 | +101.1 / +183.4, 5 of 5 |
| | cold | frame 0 painted | 8.96 | 7.97 | +52.6, 8 of 8 | +106.0 / +187.5, 5 of 5 |
| | second | the dial | 1.97 | 1.97 | +33.1, 8 of 8 | +33.0 / +32.1, 5 of 5 |
| | second | frame 0 painted | 6.15 | 6.02 | +29.4, 8 of 8 | +36.1 / +45.7, 5 of 5 |

(*measured*, ms today minus the arm, positive = the arm earlier; slopes in round trips; VOID 3 of 48 and 8 of 48 visits; the mutant's page listed the manifest twice, the line's once.) So, with the file stale: **the mutant ties on the cold open, as registered** (slope within 0.1), and **costs about one round trip on the second open** (*derived*: its no-cors request and the page's `fetch()` each revalidate, one after the other); the PR's line **saves about one round trip cold** (1.05 to the dial, 0.99 to the paint) and **a fixed ~30 ms on the second open** (8 of 8 at 40 ms; the revalidation leaves with the HTML's first bytes instead of after the scripts run). Limits: at 80 and 160 ms the line's run kept 5 paired rounds and the mutant's 7, under the registered 8, so those points support the slopes but carry no claim of their own; one synthetic study, headless Chromium, no loss, as run 1. **m2 (minor, wording)**: evidence §4's "crossorigin saves a second request here, not a round trip" and the PR body's "So `crossorigin` saves a request here, not a round trip" hold only while the file is fresh; on a stale manifest (a young file, e.g. soon after a deploy, whose heuristic lifetime is a tenth of its age) `crossorigin` is what saves the round trip, and its absence costs one on a second open. The assertion that pins `crossorigin` is therefore worth more than the evidence says.

**The A/A**: its rows give slopes within 0.20 rt on every milestone and the paired sign under 80 %; a tie, as written.

**The rows against the summary**: run 1, the mutant and the A/A re-derived from the three `.jsonl` files (slopes of per-delay medians, paired medians and signs): every number of §4's table, the mutant's and the A/A's paragraph matches to the digit.

**The warm hook modules**: the same 14 files fetched in both arms from a page that loads no code, the manifest not among them, over the same HTTP/2 connection the cold open then reuses. They remove the graph's second level in both arms alike; by §2 the saving is one round trip whether that level is warm or not (the dial waits for the later of the graph and the manifest). The slopes fit the warm count (today 3: the HTML, the modules, the manifest; the line 2). No bias to either arm; the cold-hook case stays theory, as §4 says.

**The new assertion, mutated** (`node client/viewer/list.test.mjs` on 8494f57e6): passes as is; fails with `crossorigin` dropped, with the line deleted, and with `as="script"`: three mutants killed.

**The gate**: `scripts/gate.sh --quick` on `8494f57e6`, GATE OK in 803 s, 57 steps; skipped: the ingest-build-bound steps (the gate's INGEST_BUILD unset), the native painter and window (no lavapipe), the stacks end to end (fixtures not fetched), the cross-codec arm and Firefox, and `--quick`'s decoders' rebuild and three absence checks.

**n1 (nit, process)**: PR 504's body ended with a "Generated by" footer, which CLAUDE.md rules out. This review removed it when adding its section, and the cloud session's GitHub access appended it again on the same write: it cannot be removed from a cloud session; the owner can delete the last two lines by hand.

**Verdict**: no blocker. The line does what it claims on the cell measured, and more where the file is stale. m1 and m2 are wording, for RELEASE-V0-GATHER to carry (or the branch's next commit).

## Result
1. MANIFEST-PRELOAD-REVIEW done, no blocker; PR 504 (claude/manifest-preload 8494f57e6) not merged: it goes to RELEASE-V0-GATHER.
2. Code: the dial waits on the manifest alone besides the lab's promises; §2 holds for a dialling link and the default delivery; m1: ?delivery=exact|level would tie (derived).
3. Rows of run 1, the mutant and the A/A re-derived: all match. The hook's warm modules bias neither arm.
4. Measured, the manifest made stale (mtime a day ahead), 8 rounds each: the mutant ties cold (as registered) and costs ~1 rt on a second open; the PR's line saves ~1 rt cold and ~30 ms on a second open. m2: crossorigin is worth a round trip when the file is stale; the evidence's "a request, not a round trip" holds only while fresh.
5. Assertion mutated three ways, all killed; gate --quick green on 8494f57e6 (57 steps).
6. Fixtures and limits: one synthetic study (24 frames 512x512, Q 8, groups of 8), headless Chromium in a 4-core cloud container, the deploy's nginx, TLS, HTTP/2, 100 Mbit/s no loss at 40-160 ms; the stale run kept 5 paired rounds at 80 and 160 ms (under the registered 8). No phone, no lossy link, no CA chain.
7. For the owner, in plain words: the change makes the page ask for the decoder's small fingerprint file at the very start instead of after its code has run. I checked that the connection waits for nothing else, re-computed every number from the raw rows, broke the new test three ways (it caught each), and ran the gate. The author's control had not behaved as planned; I found why: the browser kept the early copy of the file as still fresh. When I made the file count as out of date, as it does soon after a new version is deployed, the control behaved as planned and the line's one detail, the crossorigin attribute, turned out to matter more than the author said: without it a second visit would lose a round trip. Nothing to decide: two sentences of the document need a correction, and the change goes into the next release's gathering.
