# The AV1 ultrasound series of the HTTP/3 comparison

Data for `lab/host/h3.sh` (docs/transport/delivery-prior-art.md §8.1), on this branch only: `claude/h3-host-build` plus
this commit, never merged. `h3.sh place` copies the series into the host's `STUDIES` so the product serves it (W); `h3.sh`
serves it and its MP4 as files (S).

* `usb_cine-q8-g8.sbnd`, `.metadata.json`: `usb_cine` (64 frames, 512², 8-bit grey, **lossy-sourced**: docs/FIXTURES.md)
  coded at the demo's optimal quality, Q 8 G 8, as 4:2:0 (the element path's form), by `claude/us-element-play`
  `0110af423`'s ingest: `lab/av1/tools/ingest_coded.py BUILD lab/av1/data/usb_cine OUT --lossy 8 8 --exact-series usb_cine
  --grey8 420 --jobs 4`, then `pack-series`; every frame decoded back by the ingest. 64 payloads, 466 786 B; the bundle 468 187 B.
* `usb_cine-q8-g8.mp4`, `.mp4.json`: the same frames as one fragmented MP4, written by that commit's own element writer
  (`client/decode/fmp4.js`): `node lab/host/h3_mp4.mjs <that checkout>/client/decode usb_cine-q8-g8.sbnd
  usb_cine-q8-g8.metadata.json usb_cine-q8-g8.mp4`. 472 941 B, 7 563 B over the frames; `moov` at byte 28;
  codec string `av01.0.01M.08.0.110.01.01.01.1`; 25 frames a second.
