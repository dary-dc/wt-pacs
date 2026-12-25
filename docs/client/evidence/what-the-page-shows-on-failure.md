# What the page shows when something fails

**Question (the coordinating session, 2026-12-25).** Sixteen functions a reader meets when something fails were run
by no test and no visit (`docs/what-the-tests-reach.md` §Results, *Page*, on `claude/code-not-run-is-tested`, PR 876).
Does a test now reach each, and does what the page then shows read right to a reader? No new test lever in the product.

## Method (2026-12-25, measured)

* **The downloader and its cache**: one node test each beside the existing ones, on their fakes
  (`client/transport/downloader.test.mjs`, `cache.test.mjs`).
* **The page and its workers**: `client/viewer/failure-check.mjs`, run by `client/viewer/run_check.sh`. Each failure
  comes from what the check serves or does, none from the product: a frame of 200 bytes of `0x55` (the decoder
  refuses it), a digest the frame does not have, the depth-cut AV1 view of `client/contract/av1/payloads/depth-cut`
  whose exact series `cut` the host does not serve, a dialling link to a series the host does not serve, and
  `WEBGL_lose_context` called from the check's own module in the view worker (`lab/viewer/check-view.js`
  `loseContext`, `?check=lost`), which takes the context from the painter's next draw.
* **Reached**: PR 858's V8 tool (`lab/coverage/browser-coverage.cjs` on `claude/code-the-product-runs`) over the check;
  a statement's offset counts as run when a take ran it. The node tests by a mutant and by a line printed in the
  function, since node's coverage loses a module collected before the process ends (PR 876 §Method says so).
* **Mutants**: each new test against the block it claims, by hand, every one failing its test.
* **Fixtures and limits.** One container, 4 cores, Linux; headless Chrome for Testing 159.0.8154.112, SwiftShader,
  Playwright 1.63.0; node 22.24.0; the series on `/tmp`. Behaviour only: no time here is a reader's. No phone, no
  Safari, no Firefox, no real GPU: a phone dropping its context is stood in for by the extension, which loses the
  context the same way to the page but not for the same reason.

## Results

| block | reached by | mutant, failing |
| --- | --- | --- |
| `downloader.js` `start`'s `openCache(…).catch` | *a cache that cannot open* (node): its hasher's fetch refused | the `.catch` removed |
| `downloader.js` `requested`'s `onerror` | *a refused IndexedDB* (node) | `onerror` a no-op: the first dial waits forever |
| `downloader.js` `unkeep` | already: *a refused run* (node) | body removed |
| `downloader.js` `uncached` | already: *a failed decode in a group* (node) | `return false` |
| `cache.js` `store`'s remove after a dropped write | *a refused remove* (node) | a refused remove taking the store off disk |
| `viewer.js` `failed`, `withheld`, `unshown`; `view-worker.js` `onError` | a refused frame, a failed check | each handler a no-op |
| `viewer.js` the pair's `.catch` | an AV1 view whose exact series is not found | its `fail` removed |
| `paint-worker.js` `webglcontextlost`; `view-worker.js` `lost` | the painter's context lost | `onLost` not called; `lost` a no-op |
| `head.js` a dialling link's transport and its catch | a dialling link whose transport file is not found | the catch removed: an unhandled rejection |

`unkeep` and `uncached` were reached before this work: PR 876's list counts them unreached because node lost the
module's coverage. `cache.js`'s inner `.catch` is equivalent to its absence (the outer `catch` takes the error, and
a remove never fails as a full store): the test holds either way, and nobody pays for it, so nothing is changed.

**Not tested, each needing a new lever:**

* `viewer.js` `waiting`: an exact ask lost with its session, on an AV1 view and its exact pair. The check serves no
  such pair (the depth-cut view's exact series is not in the repository). *What stays*: `controller.test.mjs` drives
  the controller's own `waiting`; the page's three-line handler is read, not run.
* `viewer.js` the early dial refused (`connect: …`): a dialling link dials the host's own certificate, unpinned, and
  Chromium's WebTransport takes neither `--ignore-certificate-errors` nor the SPKI list (measured here), so the
  handshake never ends and the server is never asked. *What stays*: `dial-link.test.mjs` for the link's own refusals.

## Found: what a reader reads wrong

Measured on the check's series above, Chromium only.

1. A frame the decoder refuses reads `error: frame 0: 163048`: openjph's exception reaches the page as a number.
2. Errors name frames from 0 (`frame 0: …`) where the status line and the slice number count from 1
   (`frame 1 of 3`, `1 / 3 · …`): the reader is told of a frame that is not the one under the hand's number.
3. After a frame fails, the status line says `filling` for good: `received 2` of 3, never `fill … ms`.
4. After the context is restored and the picture is back exact (all four read-backs off by 0), the status line still
   ends `error: worker: painter: the WebGL2 context was lost`.
5. A dialling link to a series the host does not serve shows `loading…` while its dial is tried again, and its
   metadata's 404 goes unhandled (a page error): the page waits on the dial before it reads the metadata. Scope: here
   the dial never completes (above); with a host whose certificate the browser trusts, the server's refusal would end
   it as `connect: …` (theory, not run).

Each is owed a fix with its review. Raw rows: the check's output and the mutants' log beside the work's status in
`claude/work-ledger:docs/queue/`.
