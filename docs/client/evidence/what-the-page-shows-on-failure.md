# What the page shows when something fails

**Question (the coordinating session, 2026-12-25).** Sixteen functions a reader meets when something fails were run
by no test and no visit ([`docs/what-the-tests-reach.md`](../../what-the-tests-reach.md) §Results, *Page*, as at `b32070028`, PR 876).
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
* **Reached**: PR 858's V8 tool (`lab/coverage/browser-coverage.cjs` on `claude/code-the-product-runs` at `d6a5fda56`) over the check;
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

Measured on the check's series above, Chromium only. Each reading was of the status line's text, at no phone width;
the review read the page at 412 px with touch and at 800 px and added 6 and 7. All seven are fixed (§Fixed).

1. A frame the decoder refuses reads `error: frame 0: 163048`: openjph's exception reaches the page as a number.
2. Errors name frames from 0 (`frame 0: …`) where the status line and the slice number count from 1
   (`frame 1 of 3`, `1 / 3 · …`): the reader is told of a frame that is not the one under the hand's number.
3. After a frame fails, the status line says `filling` for good: `received 2` of 3, never `fill … ms`.
4. After the context is restored and the picture is back exact (all four read-backs off by 0), the status line still
   ends `error: worker: painter: the WebGL2 context was lost`.
5. A dialling link to a series the host does not serve shows `loading…` while its dial is tried again, and its
   metadata's 404 goes unhandled (a page error). *Corrected by the fix (read from the code):* the page did not wait
   on the dial, which starts at once; it awaited the metadata with nothing to take its refusal. Scope: here
   the dial never completes (above); with a host whose certificate the browser trusts, the server's refusal would end
   it as `connect: …` (theory, not run).

6. A refused frame is not seen where a reader looks: at 412 px with touch the bar is hidden and the slice reads
   `1 / 3 · …`, the mark of a picture still coming, for good; at 800 px the error is past the status line's cut.
7. A failed check's mark reads `NOT EXACT — htj2k gave X, not Y; htj2k gave X, not shown`: the last digest and
   `, not shown` read as "X, not shown".

Raw rows: the check's output and the mutants' log beside the work's status in `claude/work-ledger:docs/queue/`.

## Fixed (2026-12-25, measured)

One change each where the text is made, no flag. Checked by `failure-check.mjs` at 412 px with touch and at 800 px,
each failure's text read where it is drawn whole on screen, not only the status line's; on the product of the
tests' branch (`claude/page-failures-shown`, `0a6d99cc0`) every one of its readings below fails (20 of 20 asserts).
Same fixtures and limits as §Method.

| # | now | where; what it removes |
| --- | --- | --- |
| 1 | `error: frame 1: undecodable: the decoder refused the codestream` | `htj2k.js`: a thrown non-Error (OpenJPH's exception pointer) becomes the refusal in words; the number |
| 2 | errors name frames from 1, as the status line and the number do | `viewer.js`'s `failed`, the one place a frame is formatted; `screen.js` `lastError` reads it back from 1 |
| 3 | the fill ends: `fill … ms, 1 failed` | `controller.js`: a frame held or withheld ends its part of the fill, progress counts the withheld; `filling` for good |
| 4 | the loss leaves the status line once the context is restored | `view-worker.js`'s restore callback tells the page (`restored`); `lastError` drops a painter's loss from before it |
| 5 | `error: refused: …/series/absent/metadata answered 404`, no page error | `viewer.js` reads the metadata while the dial is tried, its refusal stopping the dial; `head.js` catches each promise the page reads later. A refusal no longer throws: it shows its reason and the page waits on nothing, so no refusal is a page error, and the series and level checks drop their allowance for one |
| 6 | the slice's mark over the picture, `NOT SHOWN — <reason>`, and its number final, `1 / 3` | `screen.js` `withheldMark`: a refused frame's failure where a failed check's already shows; the `…` of a picture never coming; the mark stops short of the slider |
| 7 | `NOT EXACT, not shown — htj2k gave X, not Y; htj2k gave X` | `markOf` and the controller's reason say *not shown* before the digests |

Mutants: one per change, each failing its test (`failure-check.mjs`, `screen.test.mjs`, `controller.test.mjs`); the
log is `claude/work-ledger:docs/queue/PAGE-FAILURES-SHOWN-FIX/mutants.log`. (3)'s level arm, a level series' whole refused,
has its own controller test since (2026-12-25): with `#progress`'s whole-withheld check removed, that fill never ends.

**Not seen on a phone until the fix below (measured, 412 px with touch):** a refusal before the first picture (5) left the screen
black, its reason on the status line, which a touch screen shows only on a tap; a missing pair read `AV1 view`, its
reason on the status line, hidden there and past the cut at 800 px.

## Fixed: a refusal before the picture, a missing pair (2026-12-25, measured)

Checked by `failure-check.mjs` at 412 px with touch and at 800 px, the text read where it is drawn whole; on
`claude/page-failures-shown-fix` `24f4441d7` its six new readings fail, 6 of 6 (the mark unseen, the label `AV1 view`), and every other passes. Same fixtures and limits as §Method.

| # | now | where; what it removes |
| --- | --- | --- |
| 8 | the mark over the picture: `NOT SHOWN — series absent is not on this server`; the status line keeps `error: refused: …/series/absent/metadata answered 404` | `viewer.js` `refuse` writes `screen.js` `refusalMark`, the mark a withheld slice already uses; any other refusal reads as written, `refused: ` dropped. Removes the black screen with nothing on it |
| 9 | the label: `AV1 view · no lossless copy to come`, grey, no button, whether the pair is refused before or after the first picture | `labelOf`'s one entry, chosen in `showQuality` while the pair is refused and the view is painted; the label is redrawn when the refusal comes after a picture. Removes a label promising nothing different from a working view |

Mutants (2026-12-25): `refusalMark` giving the reason as written fails `screen.test.mjs`; the label's entry removed
fails it; the redraw on a late refusal removed fails `failure-check.mjs`'s late arm at both widths (the arm holds
the exact series' metadata until `AV1 view` is painted). Scope: Chromium only; a refusal of the link's own fields or of the
transport file reads as its reason over the picture, not reworded, and is checked by unit test only.

**The downloader test's one failure in 24 (measured).** `downloader.test.mjs` failed once beside a release build, its
line lost. Under 8 busy loops on the 4 cores it failed 2 runs in 20, each time `both down` reading the failure of an earlier test's
world, `decoder 1 answered nothing in 10000 ms`. Two worlds (*start on need*, *a crash is recovered*) left hand-fed
decoders owing frames; 10 s later their deadline posted into the shared message list about 0.4 s before `both down`
read it, so load decides the order. The IndexedDB test's 3 s stand-in is not the cause: that test took 23–40 ms, loaded
or not. Fixed in the test: both worlds answer what they owe before they end (the release branch fixed the same leak meanwhile, PR 893, whose form is kept); no late deadline fires after it (read by a
line printed at each, three runs). Loaded again, one run in 11 failed a second way: *a silent session* found its world
still on its first dial, the world's wait for a frame capped at 500 ms; the cap is now 5 s, which only a world that
posts nothing waits out (none does: the longest waited 150 ms). With both, 20 of 20 loaded runs passed, at `eb4a213ea` only (corrected below). Raising the
same cap in the other world's helper made *all 11 frames decoded* fail 3 runs in 5 and was undone. Fixtures: the
container of §Method, node 22.24.0; the load a stand-in for a build, not the reviewer's build itself.

**Corrected 2026-12-25 (measured): six more worlds left a decoder owing a frame.** With the release merged in
(`44df77d45`), the review measured 20 loaded runs in 20 failing, `decoder 1 answered nothing in 10000 ms (lost 2 times)`.
Held 11 s before the test exits (by hand, not committed), the deadlines name their worlds: *a group lost with its
decoder*, *a late ack*, and the cache's *a lost decoder re-dispatches its copy* (three worlds) and *a kept frame in a
group that fails its decode*, each crashing or failing decoder 0 and leaving decoder 1 holding frames it never
answered, 19 deadlines in all. A deadline fires 10 s after its world, so it lands inside the run only when the run
outlasts it: load decides, not the world. Fixed in the test: each of the six answers what decoder 1 holds before it
ends (`answerAll`); no clock lengthened. Held 11 s again, none fires. Loaded (raw rows:
`claude/work-ledger:docs/queue/PAGE-FAILURES-SHOWN-FIX-2/downloader-loaded.tsv`): 8 busy loops on the 4 cores, 20 runs
in 20 pass, 13.2–14.0 s each; there the test before the fix also passes (it ran 13.4 s, the reviewer's 14–15 s), so
the fix's effect shows only with the test and the 8 loops on one core: before it 5 runs in 5 leak (8 to 19 deadlines),
after it none. On one core both also fail timing checks of their own (*all 11 frames decoded*, *the jump's frames in
its order*): a ninth of a core is past what those fakes' waits allow, and no reader's path is in them.
