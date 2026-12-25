# A threaded decoder build in a lab page

The product's decoders open one thread and start no helper: `client/decode/av1-dav1d.js` calls `_av1_open(1)`, and
neither it nor `htj2k.js` passes `mainScriptUrlOrBlob`. A lab arm that runs a threaded build (dav1d's `simd-mt`,
`lab/decode-bench/wasm/build.sh`'s OpenJPH variants) gives the decoder a glue from `loader.js` instead of the build's own:

```js
import { threadedGlue } from "/lab/decode-threads/loader.js";
const decoder = { codec: "av1", glue: threadedGlue({ glue: "/lab/.av1-build/out/simd-mt.js", name: "Dav1dModule", threads: 3 }),
  wasm: "/lab/.av1-build/out/simd-mt.wasm", dir: "/lab/.av1-build/out" };
```

`threadedGlue` returns a `data:` URL holding one line that defines the factory `name`. The product's `wasm-glue.js`
evaluates it as any glue; called, it imports `loader.js` in the decoder's worker, whose `threaded` fetches the real
glue, makes its factory the same way, calls it with `mainScriptUrlOrBlob` set to the real glue's URL (where a
threaded build starts its helpers from: a glue evaluated as a function body has no URL of its own), and, given
`threads`, makes dav1d's `_av1_open` open with that many. A `data:` URL, not a Blob URL, so a harness in Node
(`lab/av1/delivery/total-time/run.mjs`, `top-first/run.mjs`) builds it as a page does.

Users: `lab/av1/delivery/fill/page.js` (`EXT@T`), `lab/av1/decode/settings/index.html` (`ext@T`), the two
`run.mjs` above (`built(n)`), `lab/downloader-cost/page.js` (`?decoder=lab:<variant>`) and
`lab/av1/decode/memory/page.js` (a variant's `openjph`).

Cost: one more module fetch and import at a decoder worker's start, paid by these lab arms only, not by the
product's build or the vendor package beside them (*theory*, not measured).

Limits: the glue's `import` is root-relative, so the served tree must hold `lab/decode-threads/loader.js` (a
`--serve` tree older than it does not); a pinned descriptor's `sha256` is checked against the one-line glue, so
a threaded arm carries none.
