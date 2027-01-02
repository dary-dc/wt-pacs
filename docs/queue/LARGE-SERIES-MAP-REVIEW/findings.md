# LARGE-SERIES-MAP-REVIEW: findings

Row LARGE-SERIES-MAP-REVIEW, 2027-01-02. Blind (`queue-measure-2026-12-22.md` §Reviews): this session wrote none of
`docs/queue/LARGE-SERIES-MAP/page.md`. Read at the page's commits, `claude/release-v0` `c03da8432a` and
`claude/ordered-list-only` `eb9e5198e4` (that branch's tip is now `8e382b232b`; its later commits touch the lab
harnesses, the native client and `common/fod`'s Rust `want`, not the page's lines read here). Reading, arithmetic and
two Node scripts beside this file; no build, no viewer, no phone.

**Verdict: the page mostly holds. One break is larger than it says (B1), so a fix row to correct it is appended.**

## What was checked

* **Code, every `path:line` in §2 re-read.** They say what the page says, with the exceptions in B1 and m1–m4:
  `main.rs:163-164` (every codestream held until `write_bundle`), `dicom_series.py:48,99,107`, `ingest.py:145-148`
  (a process per frame), `receiver/package.rs:17` (`1 << 30`), `merge.rs:112-118` (the whole series rewritten),
  `carrier/sender/package.rs:15` (`(8 << 30) - 1`), `frame-envelope/lib.rs:8`, `wire.ts:31`, `writer.rs:112`,
  `frame_store.rs:29`, `read_path.rs:28,75-81`, `frame_pool.rs:10` (kept by count, no byte limit: `put_back` keeps any
  buffer while under 64), `head.js:15`, `list.js:108`, `fod/lib.rs` (the 64 KiB cap), `controller.js:52-55,81,83,160`,
  `downloader.js:31,33,412,508,421,426,440`, `frame-session.ts:9`, `cache.js:1,5,13,61-64,74-82,109,114` (no
  `estimate()` or `persist()` in `client/`: grep), `telemetry.js:4-6`, `tap.rs:416`, `paint-worker.js:98,114,120,209,260-263`,
  `inside.sh:48`, `window.rs:664`. code.
* **Arithmetic, recomputed.** The shapes (T 2 MiB decoded, 1,430 / 5,700 / 14,300 frames at 3:1; F 32 KiB, 91k /
  364k / 910k; D 17 MB; `dbts_b1` 852 MB), the AAPM 405 MB (2457 × 1996 × 55 × 12 bit = 404.6 MB), the fills (90 MB at
  50 Mbit/s 14.4 s; 10 GB 26.7 / 66.7 / 4.4 min), the metadata (17.5 MB digests, 37–55 MB fields at 920k), the pool
  (1.1 GB, 4 GiB), the store (19 GB, 6.4 GB), 288 MB for 12000², 71.6 min for a u32 of µs. All hold but m2 and m3. derived.
* **The one measurement, rerun** (`want-order-time.mjs`, Node 22.24, 4-core cloud container, 3 calls after a warm-up,
  g 1, frame n/2): with a direction 10k 3.6–7.1 ms, 50k 109–397 ms, 100k 429–439 ms, 200k 5.8–11.9 s; with none 3.2–3.9,
  14–15, 28–30, 57–59 ms. Quadratic, as the page says; its figures (173 ms, 4.2 s) are inside this host's spread. The same
  function with two read indices in place of `shift()` gives **the same order frame for frame** at all four n and the
  no-direction cost (3.2–3.9, 15–16, 31–33, 57–61 ms): LARGE-SERIES-VIEW-FIX's simplest form is the right one. measured,
  a function on one host, not a reader's wait.
* **Sources, verbatim.** Checked word for word: MDN *Storage quotas and eviction criteria* (the Chromium 60 %, the
  Firefox "10% of the total disk size … Or 10 GiB", WebKit "around 60%" and "around 15%", the seven-day sentence);
  Front Radiol 2024 PMC11440199 ("would generate 2,500 slices", "a stack of ten thousand slices", "A matrix of 1,024 ×
  1,024 is recommended for all reconstructions.", "The sheer volume of data …"); J Pathol Inform 2018 PMC6236926 ("e.g.,
  1–3 GB per slide", "The number of frames (tiles) is somewhat arbitrarily limited to 4 gigabytes"), read through
  Europe PMC's full text. **Not checked here** (not reached or not searched): the AAPM abstract, PMC4128330, the DICOM
  2013 talk, the conformance statement, Korean J Radiol 2020, WebKit bug 277848, MDN's canvas sentence.
* **The brief's four parts** are all answered; labels are given on every line; disk-access.md is cited, not redone.

## Blocker

**B1. The ordered list passes its 64 KiB cap at F's first gigabyte, on a jump, not only near an 8k window on a
directed scroll** (§2 *The messages*, §4 item 9). On `claude/ordered-list-only` a reader who has not yet made two steps
the same way has no direction (`controller.js:111,288-290`: `#lastStep` starts 0, a first step is "against"), so a jump
by the slider asks the still order: the two sides in turn, `c+1, c-1, c+2, …`, **every frame its own range** in
`ranges` (`downloader.js:440`). With the default preset the want is the whole window (`presets.js` *nearby*
`decode: Infinity`, `controller.js:324`), 8,192 frames for F. `list-size.mjs` gives the `want` message's JSON:

| n (F at) | window | still | with a direction |
| --- | --- | --- | --- |
| 90,000 (1 GB) | 4,000 | 56,009 B | 28,037 B |
| 90,000 (1 GB) | 8,192 | **114,697 B** | 57,381 B |
| 370,000 (4 GB) | 4,000 | 64,007 B | 32,039 B |
| 370,000 (4 GB) | 8,192 | **131,079 B** | **65,575 B** |

derived, by the product's own `wantOrder` and `ranges`. The server refuses any message over `MAX_FOD_LEN`
(`server/src/transport/wire.rs:39` `check_fod_len`). So the list breaks at **a window of about 4,200–4,700 frames when
still** (about twice as early as the page's w ≈ 8,000), for every F series from 1 GB (indeed any series with decoded
frames under ~60 KiB and more than ~4,500 frames), on the first jump away from frame 0 — the opening at frame 0 is one
range and passes. The page's *B (theory) for F* stands; its trigger and threshold are wrong, and §4 item 9's run (a
directed scroll at F) would test the milder case. The mechanism's fix (how a list of thousands crosses: a smaller
window of names, a compact form of the still order, or a cap) is a wire design for LARGE-SERIES-PLAN and the list's
line, as the page routes it; the page's lines are what is fixed now.

## Minors (for the page's fix, since it is open)

* **m1.** §4 item 1 predicts ~5 s at 370k frames; quadratic from the page's own 4.2 s at 200k gives ~14 s (4.2 ×
  (370/200)²). derived.
* **m2.** §2 *Decoding*: "The mammogram decodes in 88 ms … scaled by pixels, a 300 MB decoded L frame is ~2.6 s at 1×,
  ~11 s at 4×." The source line gives 88 / 355 ms for "the mammogram and the projections" together
  (`docs/decode/README.md:1478`). Scaled from the mammogram (3328 × 4096, 27 MB decoded: `docs/FIXTURES.md:274`) it is
  ~1.0 s and ~3.9 s, under the 10 s deadline; only from the projections (1914 × 2572, 9.8 MB) is it 2.7 s and 11 s. The
  *B (theory)* for L's decode deadline rests on which frame; say so, and keep it theory until §4 item 8's run.
* **m3.** §2 *The page*: a window of 0 empties the want only at g = 1; with groups (`decodedCount`, `controller.js:60`)
  `Math.max(2, …)` keeps two groups. L is g = 1, so the break stands; the sentence should say g = 1.
* **m4.** `format.rs:80-85` is `parse_layout`; the cap is checked in `check_frame_len`, `format.rs:73-78`. And
  `writer.rs:112`'s `as u32` runs *before* that check, so the 64 MiB cap does not hide a length past 4 GiB: it would
  wrap and could pass. No shape reaches 4 GiB a frame; a wording fix.
* **m5.** "copied to … each decoder ×5": a decoder gets the digests only (`downloader.js:787`), the view worker the
  metadata (`view.js:54`); the per-frame display fields are held twice, the digests about five times.

## Action

LARGE-SERIES-MAP-FIX and LARGE-SERIES-MAP-FIX-REVIEW appended to `docs/queue-large-series-2027-01-02.md`, and the
review added to LARGE-SERIES-RUN's needs (the queue-list head's rule), so the run's item 9 is written from the
corrected page.

## In plain words

The map is sound: its code lines point where it says, its sums come out, the one timing reproduces, and the fix it
queued for the slow scroll order gives exactly the same order at a fraction of the time. One thing is worse than it
says: on the branch with the ordered list, a reader who jumps into a long series of small frames (a functional MR of a
gigabyte, for example) sends a list twice the size the server accepts, so the jump fails. The map saw the limit but
placed it later and on a different gesture. The map's page gets that corrected, with four small figures, before the
run is planned from it; how the list should carry thousands of frames is a question for the plan.
