state: done
started: 2026-12-06 10:11 UTC
heartbeat: 2026-12-06 10:31 UTC
by: iuE4hPfA
outputs: findings here (no blocker; minors M1, M2; nits N1, N2); nothing merged, no commit to claude/delete-own-worker

## Resume

Done 2026-12-06 10:31 UTC. Nothing to resume.

Earlier notes:

Claimed. Next: read the brief (queue-2026-11-30.md §DELETE-OWN-WORKER-REVIEW), the row's status file and
`claude/delete-own-worker` from `claude/release-2026-12-04` abc59e2c7; run the gate on the tip; mutate.

Progress 10:11 UTC (worktree of `claude/delete-own-worker` 7a5c4c600): read the diff whole; every `connect` caller passes
`port`; `watchPage` returned at once in a worker, so the product (view worker) lost nothing; node consumer, downloader and
view tests green; mutants re-run: isolation condition dropped and start never posted both kill consumer.test, view.js's
downloader `onerror` reject dropped kills view.test. Found: `client/README.md` still documents `opts.worker`. Next: the gate
on the tip (host notes in DELETE-OWN-WORKER's Result), the rig mutant (`connect.catch` removed), then the findings.

Progress 10:13 UTC: second finding: `lab/page-open/codec.html`'s `?tree=` arms load a pre-split `client/downloader/consumer.js`
(last at `a4fce8729^`, makes its own Worker, has no `port`), so the page's new `port` Worker is a second, ignored downloader
there. Gate prerequisites building (wasm-pack, the WASM client, the venv, `ingest/tools.sh`) in `/tmp/claude-0/dow`;
the gate next, then the rig mutant. Command: `cd /tmp/claude-0/dow && PYTHON=.venv/bin/python scripts/gate.sh`.

Progress 10:16 UTC: prerequisites built; the full gate running on 7a5c4c600 (log /tmp/claude-0/gate.log, lost with the container).

## Result

Blind review of `claude/delete-own-worker` at `7a5c4c600` against `claude/release-2026-12-04` `abc59e2c7`, from the row's
status file and the code. **No blocker.** Fixtures and limits: the gate's own (3-frame viewer series, SwiftShader, the
contract's fake sessions); one cloud host; nothing timed, as the change runs in no product path.

**Checked, as claimed.**
1. The deletion (`26ca7da89`) is complete in code: no caller anywhere in `client/` or `lab/` passes `worker`, every
   `DownloaderClient.connect` (20 files, counted by grep) passes `port`. The product's only callers are `view-worker.js`
   `connect` and `connectExact`, both always given the page's port. *Derived*: the product lost nothing, because
   `watchPage` returns at once where `document` is undefined (`consumer.js` line 246), so the deleted `#watchPage` never
   listened in the view worker; the page's triggers reach the downloaders through `view.js` (`watchPage` -> `trigger`) and
   `view-worker.js` (`trigger` -> `client.check()` on both clients), unchanged.
2. The refusal-leaves-no-worker property and the rig fix (`8df99c81e`): mutant re-run here (the `connect.catch` line
   removed, rig rebuilt): `run_browser.sh` fails, "2 workers outlived their closed clients". Killed.
3. The consumer test's isolation check: both mutants re-run (the `opts.decode !== false` clause dropped; the `start`
   never posted): each fails `consumer.test.mjs`. Killed.
4. The removed "a worker that does not load" test is covered for the product by `client/view/view.test.mjs` ("a downloader
   that does not load fails the series" and "... fails connect"); mutant re-run (`view.js`'s `unstarted.reject` dropped):
   view 11/12, the second fails. Killed.
5. The 13 lab pages are the 13 named (av1/delivery x3, session-survival, harness x2, htj2k-tiles stage3, downloader-cost,
   faultbench, devices/visit, page-open x3); not run here either.
6. The kept fallbacks as stated: `consumer.js` line 212 `(terminate ?? close)`, `downloader.js` line 19 `consumer ?? globalThis`.
7. **The gate whole on the tip**: `PYTHON=.venv/bin/python scripts/gate.sh`, **GATE OK in 823 s**, the decoders rebuilt to
   the committed bytes (docker); skipped by name as the row's run: the native painter and window, the stacks end to end,
   the viewer's cross-codec arm and Firefox, the web host's check.

**Minors (for whoever keeps the probe; not blockers, nothing merges).**
* **M1** `client/README.md` lines 620-621 still document `opts.worker` ("the downloader's own script: boot.mjs boots it
  from a bundle or a blob"), an option the probe deleted. Now the page's `port` Worker is made from that script
  (`first-byte.html`'s `boot()`); the two lines should say so.
* **M2** `lab/page-open/codec.html` `?tree=` arms (`coldrtt.mjs` `-before`/`-init`) import a pre-split
  `client/downloader/consumer.js` (its last form, `a4fce8729^`, makes its own Worker and has no `port`). The page now also
  makes `new Worker(<tree>/downloader.js)` and passes it as `port`, which that consumer ignores: those arms boot two
  downloader workers, one idle and never ended, during a cold-start measurement. Pass `port` only when `old` is unset.

**Nits.** N1: `connect(url, certHash, opts)` lost its `= {}` and a missing `port` now throws a TypeError from the
constructor ("Cannot set properties of undefined") rather than a named refusal; no product path reaches it. N2: a lab or
rig caller whose `port` Worker fails to load now waits for ever (the old `onerror` reject is gone); the page's own path is
tested, the lab's is not.

**For the owner, in plain words.** The probe removed a way for the downloader's page-side object to start its own
background thread. I checked that the real viewer never used it: the viewer always makes the thread itself and hands it
over, and the bits of page-watching that went with it never did anything inside the viewer's thread anyway. The tests that
the change rewrote still catch what they claim (I broke the code on purpose four ways and each time a test failed), and the
full check suite passes on this branch. Two small things to tidy if the deletion is kept: one paragraph of the client's
README still describes the removed option, and one lab page that compares against an older copy of the client now starts
an extra, unused thread in that comparison. Recommendation, not a decision: the deletion holds up; API-V0-OPTIONS and the
owner decide whether to keep it.
