# What the browser keeps for a `<video>`, and what the page controls of it

The owner's question (2026-12-22): can we control what the browser keeps for a `<video>`? Two uses apart: a plain `src`
fetched by the browser itself over HTTP/3 (the shelved clip by URL, [`../../design/us-element-play.md`](../../design/us-element-play.md) §8),
and Media Source, where the page appends what it fetched (the same page, §2.2). It does not repeat that page, nor the
transport race in [`../../transport/evidence/h3-fetch.md`](../../transport/evidence/h3-fetch.md). Every claim is labelled
**source** (quoted, with where and when it was read), **read** (from engine code, named file), **derived**, **theory** or
**measured**.

## 1. The decision, its outcomes, the predictions (pre-registered 2026-12-22, before the first counted run)

**Decision.** Whether what the browser keeps for a `<video>` alone discards the element for a scrolled stack, for a cine,
or for neither. It does not decide the element's other costs (the exact frame, window and level, the first picture: the
design page's §2.4 and §3).

**Outcomes and what each leads to.**

* **A. The page can hold what it needs.** Under Media Source, `buffered` is what we appended until we `remove()` it or the
  engine's quota is reached, and the quota is far above a clip; under a plain `src`, a clip is fetched once and kept while
  the element lives. Buffer control discards nothing; the element is judged on its other costs.
* **B. The engine drops what a cine needs while it plays.** Eviction under a clip's size, by the engine's own choice,
  forcing a refetch inside a loop. Discards the element for a cine.
* **C. Nothing the page can hold serves a scrolled stack.** The element keeps coded bytes; a stack scrolled frame by frame
  is a seek a frame, each decoded from its group's key frame, and the decoded frames are the engine's. If so, buffer
  control is not what decides a stack: the seek's decode is (the design page's §7, option D).

**Predictions (theory, from §2's sources), and what refutes each.** The cell is headless Chromium on a cloud container:
behaviour and byte counts only, no time quoted as a phone's.

| | prediction | refuted if |
| --- | --- | --- |
| P1 | plain `src`, `preload=auto`: a clip under 25 MiB is fetched whole and stays buffered whole; a seek ahead and a seek back after the fill send no request | a request or more than 2 % of the file's bytes on the wire after `buffered` covered the clip |
| P2 | plain `src`, `preload=metadata`: under 64 KiB of the body before a play or seek (Chromium's 2 MiB preload shifted down by 6) | more than 64 KiB on the wire before the first seek |
| P3 | plain `src`, a reload of the page in the same browser: the response is revalidated from the HTTP cache, under 5 % of the file on the wire | a full refetch |
| P4 | Media Source: `buffered` is exactly what was appended; `remove()` takes it out by `updateend`; a seek back into a removed range shows nothing until the page appends it again | `buffered` differs from what was appended, or a removed range plays |
| P5 | Media Source under a forced quota (`--mse-video-buffer-size-limit-mb=1`, a clip larger than 1 MiB): the engine evicts by itself, ranges before `currentTime` first; `appendBuffer` throws `QuotaExceededError` only when nothing can be evicted | the buffer passes the quota, nothing is evicted, or an append is refused while ranges behind `currentTime` remain |
| P6 | Media Source, a reload: nothing kept; the page's own fetches decide what crosses the wire (with the HTTP cache, a revalidation) | — (a check, not a claim) |

**Protocol.** Fixture `usb_cine` (64 frames 512², 25 a second, lossy-sourced: `docs/FIXTURES.md`), and for the forced quota
`usb_cine_long` (515 frames, the clip it is cut from), each coded here by FFmpeg's SVT-AV1 at 8-bit 4:2:0 with a key frame
every 8 frames (a stand-in for the product's writer, which is shelved at `ee46397bf`: the bytes are not the product's, the
buffering rules are the engine's). A progressive MP4 (`moov` first) for the plain `src`, a fragmented one (a fragment a
group) for Media Source. Served by a small HTTP/3 server on loopback (aioquic, single byte ranges, `ETag`,
`Cache-Control: no-cache`, as the product's `element.conf` sets), which logs every request, its range and the bytes it
queued, and counts every UDP byte it sends. Headless Chromium (Playwright's) with `--origin-to-force-quic-on`. The arms
(src-auto, src-metadata, mse, mse-quota) run in a seeded shuffled order, three rounds, a fresh browser each run. Steps a run:
load, wait for the fill to settle, seek ahead (2.2 s), seek back (0.2 s), reload; `buffered` and the server's bytes read
after each. Raw rows: `lab/video-buffer/rows/`.

## 2. What the sources say

*(written with the results)*

## 3. Results

*(after the runs)*
