# WASTE-OPEN-REVIEW: findings

2026-12-22, blind (this session wrote none of WASTE-OPEN). Read: `docs/queue/WASTE-OPEN/page.md`, its status file's
Plan, `claude/waste-open` `10e7fff00` (`lab/page-open/open-counts.mjs`, rows `lab/page-open/rows/open-counts-2026-12-22.json`).

## What was checked, and how

* **Recomputed from the rows** by [`recompute.py`](recompute.py) (output [`recompute.txt`](recompute.txt)), the page
  `client/viewer/index.html` at `822bfd511` added by hand (the script leaves `/` without bytes).
* **Rerun here** once (`NODE_PATH=$(npm root -g) node lab/page-open/open-counts.mjs OUT 1`, release build of
  `series-server` and `pack-series` at `10e7fff00`, headless Chromium, 4-core cloud container): rows
  [`rerun-rows.json`](rerun-rows.json). The host's request sets cold and warm are identical to the three committed rounds.
* **Images**, measured: Docker Hub's manifests read here. `nginx:1.29-alpine-slim` resolves to the index
  `sha256:c9366b8c…`, its config `NGINX_VERSION=1.29.8`; compressed layers amd64 5.74 MB (7 layers), arm64 6.10 MB;
  the current pin `sha256:5616878…` amd64 25.99 MB, arm64 25.81 MB, the same first 7 layers plus one of 20.25 / 19.72 MB.
  No `load_module` anywhere in `deploy/`; the compose healthcheck's `wget` and the entrypoint's `sed`, `grep`,
  `envsubst` are in the slim base (busybox; `envsubst` kept by its own `RUN`, read in its history).
* **Glue**, measured on the committed files: `openjph.js` 55 574 B, `dav1d.js` 10 779 B / 3 446 B gz;
  `openjph.js` at gzip -6 is 14 645 B by node's zlib (the rows), 14 535 B by Python's: the zlib build, not the file.
  `inside.sh:44-49` links with `--bind` and `-fexceptions`; `EMSCRIPTEN_BINDINGS` at `htj2k_decoder.cpp:198`.

## Confirmed

Raw bytes 541.2 KB; JS run before the first picture 122.1 of 202.0 KB in round 0 cold (118.5–127.6 over the six
committed visits and the rerun's two, 59–63 %); 36 host requests cold, 4 warm, nothing twice on the wire; the decoder,
glue and hasher 96.6 KB gz; fixes A and B's sizes and premises.

## Findings (none blocks; corrected in place on the page)

1. **Cold bytes gz do not recompute**: the rows give 170 459 B + the page's 3 659 = **174.1 KB**, JS 73.3 KB (+0.5 the
   manifest), not 176.0 / 75.7. Ratio to the ~135 KB floor 1.29, not 1.30. No verdict moves.
2. **`/visit-report` is inside "to the first picture"** in every visit: the snapshot lands after the status line, and
   the page itself says the offer follows the picture. To the first picture: 35 host requests cold, **3 warm, the
   floor: ratio 1.0, not 1.33**. The warm round 1's "first" snapshot was taken after the fill had ended (`received 24`):
   the snapshot is loose by up to a fill; host counts unaffected.
3. **The request floor omits the hasher**: the bytes floor counts `xxh3.wasm`, the request floor of 9 does not; 10,
   cold ratio 3.5 (35/10).
4. **An arm planned and not run**: the Plan's third variant, "the list page first", was not counted and the page does
   not say so. Added as a limit; `list-preload`'s earlier evidence is what speaks to it.
5. **Verdict (1) and the owner's summary cite half of a line.** `docs/ARCHITECTURE.md:1433` says a bundle or a blob
   alone moves nothing on HTTP/2, and in the same line that the page carrying the worker graph and the consumer took
   **−1.14 round trips off the first frame on HTTP/2** (`lab/page-open/README.md` §The worker graph's boot: also
   −1.3 / −1.4 on HTTP/3), opt-in, with "which opt-in rows of §The session open to take" an open owner's call
   (`docs/ARCHITECTURE.md` §Open). The requests' count is not the cost; the open's depth is, and about one round trip
   of it waits on that decision. Measured on the lab's downloader page, not the viewer: scope as there.
6. **Pre-registration, process.** The Plan pushed at `19e251635` (15:43) holds the method but no predictions or what
   refutes them, which this file's rules ask the page to open with; the counting script was pushed at 15:48, after the
   stated first count at 15:46. The counts are deterministic (reproduced here), so nothing was chosen among runs: no
   number moves, recorded so the next measuring row pushes its predictions first.

## Verdict

The measurement stands within its fixtures (TS client, one HTJ2K grey-16 series ×24, headless Chromium on a dev host
over HTTP/1.0, counted not timed, AV1 and the WASM client not counted, image start not timed). The two fix rows
(WEB-IMAGE-SLIM, OPENJPH-C-ABI) are confirmed as written. Not merged, per the row: nothing to merge. No fix row:
findings 1–4 and 6 are corrected in place; finding 5's action is the owner's decision already open.
