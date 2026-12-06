state: done
started: 2026-12-06 08:16 UTC
heartbeat: 2026-12-06 09:22 UTC
by: MXRfYxXG
outputs: claude/delete-fill-cancel 2bb2bfe76 (8 commits on claude/release-2026-12-04 abc59e2c7); no PR (the row's output names none); not merged
## Resume
Done. Nothing owed. The branch is the probe, whole and green; API-V0-OPTIONS reads it; the owner decides.

## Result

**Deleted** (product, commit cbe09b522): the downloader's `fill` and `cancel` commands, `start`'s `fill` config, the
`generation` counter and every `gen` it stamped (records, decode messages, decoder replies, frames, failures, acks), the
consumer's `fill()`, `cancel()`, `#gen`, `#cancels` and `cancelled`, and the AV1 decoders' request identity in their
group-chain check (now the index alone). Product modules: 96 lines out, 35 in; `downloader.js` 959 to 920 lines.
Measured on the base before deleting: the product sends neither (`view.js` and `view-worker.js` pass `fill: undefined`;
`want`, `ack`, `check`, `metrics`, `close` to the view's downloader, `ask` to the exact one).

**What broke, and why** (the gate on cbe09b522 alone, every client step run one by one so none hid another):
* `downloader.test.mjs`, `consumer.test.mjs`: their tests reached the downloader through `fill`, and two tested
  `cancel` itself. Ported to `want` (askDepth 1 where a test needs its frames as one run, as a fill was); the ask
  after a cancel and the cancel half of the read in flight deleted with what they tested.
* `run_browser.sh` (116 FAIL lines): the contract's dispatch rig drives the downloader with `fill` almost everywhere,
  and 11 of its tests are about `cancel` or a cancelled request's late frames, done and failures. The rig now wants
  (askDepth 1 by default); the 11 are deleted; the decoder-order test loses its other-request case; the surface clauses
  that end a stream skip the downloader, which ends none of its own.
* `run_check.sh`: the viewer check's protocol cancelled a fill; now it asks the last frame.
* `scripts/perf_counts.mjs` hung (its whole-series cell started with `fill`); now a want: all 9 counts equal the baseline.
* `run_wire.sh`'s ask-during-fill on the real server, downloader arm: now a want; 6 of 6 runs pass.
* Not gated, ported one word each and **not run**: 7 lab pages plus `lab/harness` (its cancel step deleted) and
  `lab/faultbench`. `lab/av1/delivery/top-first` now follows the want's order rule, not the fill's runs.

**Why it existed** (`docs/ARCHITECTURE.md` §Messages before this branch; the clone is shallow, its first commit is
ce06e946b of 11-16, so the introducing commit is not named): the page view stepped by cancelling the last request, and
the generation kept a frame decoded for a cancelled request from reaching the consumer under the new one's index.
Both downloaders now serve one request for life, so nothing outlives the request it was made under.

**Two things the generation did besides cancel** (found by the gate, *measured*): (1) it dropped the downloader's
index -1 failure after the start (the last decoder lost), which carried no generation; without it `onError` got frame
-1. The consumer now drops index -1 by name; `framesWithNoDecoderLeftAreNamed` fails without that line. (2) The AV1
decoders' chain check keyed on it; now on the index.

**Not covered once cancel is gone** (read from the code, not run): `resume()`'s "nothing owed" return between
re-dials (its test was `aCancelBetweenRedialsEndsThem`) is now reachable only if every owed frame fails mid-resume;
removable or untested, not decided here. **Exposed**: the transport's `endStream` has no caller left in the product
(the downloader's only calls were in `cancel` and the cancel-during-dial path): the next deletion candidate.

**Product behaviour**: not moved by any check here: the viewer's check (both views, Chromium) green, the contract
rig over TS, WASM and WebSocket green, perf counts equal. **Mutants** 4 of 4 killed (index -1 drop; no reading state;
a run's refusal failing every frame of its range; the chain check without the index). **Gate**: the whole
`scripts/gate.sh` green on 2bb2bfe76 in a cloud container, 9 skips by name (the ingest's coders unbuilt, the stacks
unfetched, no nginx, no lavapipe or GL display, Firefox). Headless Chromium only; no phone.

**For the owner, in plain words.** The downloader had a second way to be told what to fetch, "fill these frames",
and a way to say "forget all that", cancel. The viewer stopped using both when it moved to "want": it now says, each
time the reader moves, the frames it wants next, in order, and the downloader works that list out. Every request
carried a counter so that, after a cancel, a picture meant for the old request could not slip in under the new one.
With no cancel there is nothing to slip in, so the counter goes too. The product never used any of it, but the tests
did: they were written when fill was how you talked to the downloader, so about a hundred of them used it. Most were
testing something else (decoders, survival, the cache) and now say "want" instead; the eleven that tested cancel
itself are gone with it. Two surprises: the counter was quietly hiding one message (a "start failed" that arrives
after the start), now hidden on purpose and tested; and the transport's "end this stream" call is now unused too.
Nothing a reader sees changed. Owner decision: keep the branch (it removes about 60 product lines and about 300 test
lines) or drop it; the API options row reads it.
