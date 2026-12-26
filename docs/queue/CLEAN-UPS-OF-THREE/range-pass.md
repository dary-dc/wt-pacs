# Item 1, the JavaScript range pass: found in use, not moved

*Read 2026-12-26 at `claude/release-v0` `2c2fc1849`.* The brief says: "Read what each part is for before removing it;
anything found in use stops that item and is written down."

`client/decode/htj2k.js:79`: `dec.getRange ? dec.getRange() : finish(view, info.bitsPerSample, info.isSigned)`. The
product's build has `getRange` (`htj2k_decoder.cpp:218`), so no reader runs `finish`; npm's package
(`client/decode/wasm/vendor/openjph`, fetched by `fetch_openjph.sh`, as `gate.yml` does) has none. Users of `finish`
through a decoder without `getRange`, beyond the page's list (`lab/decode-bench/parity.mjs`, `htj2k.test.mjs`):

* **The gate's contract rig** (`client/contract/dispatch-rig.ts`): `realDecoders` runs the product's downloader and
  decoder worker on "the package" beside "the product's build" in three checks (an undecodable frame, wire bytes
  behind a decoder, the frame check), and `aFrameCarriesItsDecodersRangeOrItsOwn` asserts "a decoder without one gets
  the worker's pass". With the fallback dropped, every frame through the package arm fails, so those four checks fail.
* **Two lab benches** load `/client/decode/decoder.js` on the package: `lab/av1/bytes/frame-groups/page.js:10`,
  `lab/av1/decode/memory/page.js:16`.

Options for the owner (*not done*): (a) keep `finish` as it is; (b) move it to the lab and drop the package arm from the
four contract checks (the product's build then the only real decoder they run) and point the two benches at the build;
(c) keep the package arm but give it a lab glue that adds `getRange` from `finish`, as `range-glue.js` adds one today.
