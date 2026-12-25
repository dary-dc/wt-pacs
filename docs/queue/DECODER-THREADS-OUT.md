state: done
started: 2026-12-25 18:42 UTC
heartbeat: 2026-12-25 18:54 UTC
by: NEK4aJHF
outputs: claude/decoder-threads-out, 987df2b07, PR 911

## Resume

2026-12-25 18:54 UTC: 2026-12-25 18:54 UTC: done on claude/decoder-threads-out 987df2b07, draft PR 911; checks in docs/queue/DECODER-THREADS-OUT/; next: ledger.py done
2026-12-25 18:46 UTC: 2026-12-25 18:46 UTC: code pushed 8a27dec65 (loader, four lab users, product hooks out, flip glue split); next: Chromium checks of the loader and the flip glue, then gate, line doc, PR
2026-12-25 18:44 UTC: 2026-12-25 18:44 UTC: branch claude/decoder-threads-out at 9c7399ff8; next: lab/decode-threads/loader.js and the four lab users
2026-12-25 18:44 UTC: 2026-12-25 18:44 UTC: branch claude/decoder-threads-out at 9c7399ff8 (release-v0); next: lab/decode-threads/loader.js and the four lab users, then the product's hooks out and the flip glue
2026-12-25 18:42 UTC: claimed. Next: the brief.

## Result

Done on `claude/decoder-threads-out` `987df2b07`, draft PR 911 into `claude/release-v0`; not merged.
The product: `av1-dav1d.js` opens dav1d with `1`; `mainScriptUrlOrBlob` gone from it and `htj2k.js` (the comment too). The lab: `lab/decode-threads/loader.js` (plan a), used by `fill/page.js`, `decode/settings/index.html`, `total-time/run.mjs`, `top-first/run.mjs`; `c_arm.js` drops `threads: 1`. One change from the brief: the one-line glue is a `data:` URL, not a Blob URL, so the two Node harnesses build it as the pages do. The flip check: `flip-glue-first.js`, `flip-glue-all.js` over `flip.js`, `dispatch-rig.ts` pointed at them.
Checked (cloud container, Linux x86-64, headless Chromium; behaviour, no time): page → module worker → module decoder worker, the loader's glue is fetched and its import runs (plan a stands; b not needed); the product's built dav1d through the loader decodes `g8.av1` at 1 thread, and at 2 its `_av1_open` fails (-48) on this unthreaded build, so the count reaches it; with the wrap mutated out it opens. Built OpenJPH through the loader decodes `grey-16.j2c`. `dispatch` rig over the TS client 299/299; `flip.js`'s flip removed 297/299 (both flip checks fail); `-all` made `-first` 298/299. `downloader` rig over TS 52/52. Node tests, the two type-checks, comment budget, line-doc sizes pass; the link check's 3 unresolved are the base's. Rows and logs: `docs/queue/DECODER-THREADS-OUT/`.
Not run: `scripts/gate.sh` stops at its prerequisites (no WASM transport build; a worker installs none), so the `-wasm` rigs, the contract suite and the worker-safe check did not run. The threaded builds (`simd-mt`, the OpenJPH variants) need an emsdk install, not done: no threaded variant ran, so `mainScriptUrlOrBlob` reaching a real threaded build is unchecked. CI has not run.
Limits (this row, by reading): the glue's import is root-relative, so a `--serve` tree older than the loader cannot run a threaded arm; a descriptor with `sha256` would pin the one-line glue, so threaded arms carry none.
In plain words: the decoders the reader runs no longer carry two settings only lab experiments used (a thread count and a script address for helper threads). The lab experiments that need them now get them from one small lab file that wraps the decoder at load time. The product's behaviour does not change: it always ran with one thread. What is still unproven is a run on an actual multi-threaded build, which this container could not build.
