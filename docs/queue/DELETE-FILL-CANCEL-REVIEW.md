state: done
started: 2026-12-06 10:06 UTC
heartbeat: 2026-12-06 10:42 UTC
by: jSF48fEY
outputs: findings in this file; nothing merged; DELETE-FILL-CANCEL-FIX and -FIX-REVIEW appended to docs/queue-2026-11-30.md
## Resume
Done. Nothing owed by this row. The fix rows are appended; API-V0-OPTIONS does not wait on them (none of the findings changes what
the probe shows about the product).

## Result

Read blind from DELETE-FILL-CANCEL's status file: `claude/delete-fill-cancel` at `2bb2bfe76` against `claude/release-2026-12-04`
`abc59e2c7`, every product line of `cbe09b522`, every ported test. **As evidence the probe holds; as a change to adopt it has
three blockers**, all outside the product's behaviour.

**What holds** (*measured* here unless marked):
* The deletion in the product modules is right. `view.js` and `view-worker.js` send no `fill` and no `cancel` on the base
  (read). The generation was constant for a downloader's life once nothing cancelled, so each `gen` guard removed was always
  true (*read from the code*); `epoch` still fences a dead session's callbacks. `endStream` has no product caller left (only the
  contract's clauses call it): agreed.
* The two other jobs the generation did are kept and tested. Index -1 after the start: dropping `if (m.index < 0) return;` fails
  the dispatch rig's `framesWithNoDecoderLeftAreNamed` (752/753, "with none left, both frames are named (-1,0,1)"); the stranded
  frames are failed by name by `failQueued` (read). The AV1 chain check without the index fails three group clauses (750/753).
  Both mutants are not killed by the node tests; the browser rig kills them.
* `resume()`'s "nothing owed" return: during a re-dial `wanted` shrinks only through `fail()` (an arrival is fenced by `epoch`;
  `want` and `ask` await `resuming`), so it is reached only when every owed frame failed between tries (*read*): agreed, untested,
  a removal candidate.
* The eleven deleted rig tests and `anAskAgainAfterACancelIsServed` each test `cancel` or a late frame of a cancelled request:
  nothing that remains.
* **Gate** on `2bb2bfe76`, whole, in two parts (*measured*): `scripts/gate.sh` with `PYTHON=.venv/bin/python` green through every
  step up to the decoders' rebuild (contract over TS/WASM 52/52 each, dispatch over TS 753/753, over WASM 83/83, the viewer's check
  both views, ask-during-fill 6 arms 3/3, perf counts); the rebuild failed once on a Docker Hub pull and was then run by hand with the
  three absence checks after it, each green. 9 skips by name (the ingest's coders unbuilt, the stacks unfetched, no nginx, no
  lavapipe or GL display, Firefox). Cloud container, headless Chromium only; no phone.

**Blockers to adoption** (each a fix, none a product behaviour):
* **B1. The docs still describe what was deleted as live.** `docs/ARCHITECTURE.md` §The first fill ("It rides with `start`:
  `connect(url, hash, { fill })`", the start config the branch deletes); the states paragraph ("`generation` (the request) and
  `epoch` (the session) move on different events — a cancel keeps the session"); the consumer's API ("`fill(indices)`, `want`,
  `cancel()` … every delivered frame carries its `generation`", "`onError({ frameIndex, reason, generation })`"); §Re-dial
  ("The request's generation does not change"). In the product, `view.js:88` still passes `fill: undefined`, which nothing reads.
* **B2. A lab page still calls the deleted method**: `lab/htj2k-tiles/improve/stage3/page.js` lines 222 and 241, `bandsClient.fill`
  and `oqClient.fill` on `DownloaderClient`s: a `TypeError` when run. Not in the author's list of ported pages; not gated.
* **B3. A ported test lost its own mutant.** `aFillOfKeptFramesAsksNothing` says "Mutant: `addToFill` ignores the cache". On
  `abc59e2c7` that mutant fails it ("nothing asked (runs [[0,3]])"); on `2bb2bfe76` it passes, because a want of kept frames is
  served by `serveKept` and never reaches `addToFill`. `addToFill`'s cache branch is now untested (reachable, by reading, only
  through `wholeGroups` at G > 1 with part of a group kept): a test for it, or its removal with the reason.

**Nits**: `gen` still written in seven test and rig files (`client/contract/fake-decoder.js` echoes `m.gen`, `dispatch-rig.ts`
1160-1162, `decoder.test.mjs`, `av1.test.mjs`, `depth-cut.browser.mjs`, `window.test.mjs`, `view.test.mjs`'s `fill`), all
undefined now; `aFillOfKeptFramesAsksNothing`'s and `aFillOwedWhenRedialsRunOutIsLost`'s names. Pre-existing, not this branch's:
the `records.get(index) !== rec` guards in `read()` and `toWire()` survive their removal in the node tests on both commits.

**For the owner, in plain words.** The branch removes two commands the viewer stopped using ("fill these frames" and "forget all
that") and the counter that kept a cancelled request's pictures out of the next one. I checked it the way a skeptic would: each
deleted guard was always true once nothing cancels, the two side jobs the counter did are kept and each has a test that fails when
it is removed, and the whole gate passes. What is not finished is the cleanup around it: the architecture document still teaches the
old commands, one lab page still calls one and would crash, and one test now checks a path it no longer reaches. Those are small and
are queued as a fix; none changes what a reader sees. Your decision is unchanged: keep the branch (about 60 product lines and 300
test lines out) or drop it; the API options row reads it.
