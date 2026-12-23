# What does the product still need cross-origin isolation for?

Read 2026-12-22 from the code at `claude/release-v0` `524e57ed0` and from public documentation; nothing run on a
phone, a browser or the lab host. The tree after the lab's clock sources left the product (PR 637,
`claude/lab-out-of-product` `b1c7a996f`) was read as well: where it differs, it says so.

**Decision.** `DownloaderClient.connect` refused a page that is not cross-origin isolated, "the cine's clock waits on a
`SharedArrayBuffer`". If something the product runs needs isolation, the reason is corrected to it; if nothing does,
the refusal goes (a page served without the headers then works), and whether the deploy keeps sending the headers is
the owner's.

## Sources (quoted verbatim, read 2026-12-22)

* MDN, `SharedArrayBuffer`, *Security requirements*: "To use shared memory your document must be in a secure context
  and cross-origin isolated." and "Unless the two headers mentioned above are set, the various `postMessage()` APIs will
  throw for `SharedArrayBuffer` objects." and "the constructor on the global object is hidden, unless the two headers
  mentioned above are set."
* MDN, `Window.crossOriginIsolated`: "A document will be cross-origin isolated if it is returned with an HTTP response
  that includes the headers: `Cross-Origin-Opener-Policy` header with the directive `same-origin`.
  `Cross-Origin-Embedder-Policy` header with the directive `require-corp` or `credentialless`." and "Access to the APIs
  must also be allowed by the `Permissions-Policy` `cross-origin-isolated`. Otherwise `crossOriginIsolated` property will
  return `false`" and "the default allowlist of the directive is `self`".
* MDN, `Performance.now()`: "`performance.now()` is coarsened based on whether or not the document is cross-origin
  isolated." "Resolution in isolated contexts: 5 microseconds" "Resolution in non-isolated contexts: 100 microseconds".
* MDN, `Cross-Origin-Embedder-Policy`, `require-corp`: "A document can only load resources requested in `no-cors` mode
  from the same origin, or resources that have explicitly set the `Cross-Origin-Resource-Policy` header to a value that
  allows it to be embedded." and "The policy applies to loaded resources, and resources in `<iframe>`s and nested frames."
* MDN, `Cross-Origin-Opener-Policy`, `same-origin`: "A document with `same-origin` will always open a document with
  `unsafe-none` in a new BCG." and "When opened in a new BCG, any references between the new document and its opener are
  severed".

## 1. What in the product would need isolation, and where it is reached

| Candidate | Where | Reached by the product? |
|---|---|---|
| The cine's `wait` clock (`Atomics.wait` on a `SharedArrayBuffer` cell) | `client/view/clock.js` `SOURCES.wait` at `524e57ed0`; `lab/frame-clock/sources.js` after PR 637 | **No.** The viewer calls `view.play(cineFps)` (`client/viewer/viewer.js:138`), whose `source` defaults to `"timeout"` (`client/view/view.js:162`); only a lab names another. |
| Frames as `SharedArrayBuffer` | `client/decode/frame-buffer.js`, on `shareFrames(m.pixels === "shared")` (`client/decode/decoder.js:19`) | **No.** `pixels` is a `LAB_KEYS` entry (`client/transport/consumer.js`), set only through `lab/viewer/levers.js`; the product's frames are transferred `ArrayBuffer`s. |
| A threaded WASM decoder | `client/decode/wasm/dav1d/build.sh` builds a `simd-mt` (`-pthread`) variant | **No.** The shipped build (`client/decode/wasm/build/inside.sh`) is `-msimd128` with no `-pthread`; the three shipped modules' memory sections carry flags `1` (a maximum, not shared), and their glue names neither `SharedArrayBuffer` nor `Atomics` (read with a WASM section parse and `grep`, 2026-12-22). |
| The transport's WASM | `client/transport/wasm/build.sh` | **No.** `wasm-pack build --target web` with `RUSTFLAGS` `--cfg=web_sys_unstable_apis` only: no atomics. |
| `Atomics` elsewhere | `client/contract/fake-decoder.js` | **No.** A contract test rig's decoder. |
| A 5 µs `performance.now()` | every timing the client takes | **Not needed** (theory): the product's clocks are in milliseconds (a cine period is `1000 / fps`); 100 µs resolution moves none of its decisions. The lab's sub-millisecond timings (`docs/ARCHITECTURE.md` §Priced before the shape was chosen) are a lab's, served by `server/dev-server.py`, which keeps the headers. |
| Telemetry's `cross_origin_isolated` | `client/telemetry/tap.ts` | Reports the flag; needs nothing. |

**Verdict (read, scope: the shipped client at `524e57ed0` and PR 637's tree):** nothing the product runs needs
cross-origin isolation. Its two users are the lab's `wait` clock and the lab's `pixels: "shared"`.

## 2. What isolation costs the deployment and a reader

The deploy sends `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Embedder-Policy: require-corp` and
`Cross-Origin-Resource-Policy: same-origin` on every response (`deploy/nginx/wt-pacs.conf.template`), checks them on
every path (`deploy/check_equivalence.sh`) and gates a deploy on the embedder header (`deploy/deploy.sh:28`). Derived from
the sources above, not measured:

* **Embedding.** A viewer framed by another origin (a records system's page) is isolated only if that page is itself
  isolated and grants `allow="cross-origin-isolated"` (the default allowlist is `self`). Until now `connect` then
  refused, so the viewer could not run framed by an ordinary host page. An isolated host page of another origin is in
  turn kept from framing it by the viewer's own `Cross-Origin-Resource-Policy: same-origin` (derived from the
  `require-corp` sentence's "resources in `<iframe>`s"; not tried).
* **Opening and being opened.** A page that opens the viewer in a window, or that the viewer opens, from another origin
  loses its reference to it (`window.opener`): a launch-and-message hand-off from a records system does not work.
* **Loading.** Any resource from another origin needs CORS or a `Cross-Origin-Resource-Policy` that allows it. The viewer
  loads none today, so this costs nothing now (read: `client/viewer/list.js` and the page's CSP, scripts from its own
  origin only).
* **Others embedding ours.** `Cross-Origin-Resource-Policy: same-origin` stops another origin loading the viewer's files.

None of these is exercised by the current deployment, which serves the viewer as its own top-level page.

## 3. The change (draft PR from `claude/isolation-need`)

* The refusal is dropped from `configOf` (`client/transport/consumer.js`): a page that is not isolated starts, decoding
  or not. Its test fails on the parent (`consumer.test.mjs` `aPageNotIsolatedStarts`: the parent throws "the cine's
  clock waits on a SharedArrayBuffer").
* The lab's `pixels: "shared"` is refused on a page not isolated, where it needs isolation (`lab/viewer/levers.js`);
  its test fails on the parent and on the inverted condition.
* The headers stay: the deployed page is isolated as before, so nothing the reader sees changes. The lab's `wait`
  clock keeps working wherever the dev server serves it.
* **The owner's:** whether the deploy keeps the three headers. Keeping them costs the embedding and opener cases above
  and buys nothing the product runs; dropping them is one block of `deploy/nginx/wt-pacs.conf.template`, the two checks
  in `deploy/`, and `deploy/README.md`'s paragraph.

## Fixtures and limits

No fixture: a reading of code and documentation. Not run in a browser; the browser claims are MDN's, quoted above, and
the embedding consequences are derived from them, not tried. The shipped WASM was read from the committed
`client/decode/wasm/built/` at `524e57ed0`.
