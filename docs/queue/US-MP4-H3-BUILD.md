state: done
started: 2026-12-12 14:55 UTC
heartbeat: 2026-12-12 15:41 UTC
by: jobr8Dai
outputs: claude/us-mp4-h3-build ef0fbb10f (from claude/release-v0 ec48c80dd); draft PR 525 into claude/release-v0; evidence in docs/queue/US-MP4-H3-BUILD/
## Resume
2026-12-12 15:41 UTC: done. Nothing to resume. Next: US-MP4-H3-BUILD-REVIEW (a session other than jobr8Dai) reads PR 525.
2026-12-12 15:28 UTC: first whole gate failed at url.mjs only (a seek read at a stale frame callback: harness wait); fixed at ef0fbb10f, 3/3 runs clean. Whole gate re-running on ef0fbb10f. Next: PR body at /tmp/claude-0/pr/body.md (lost with the container: rewrite from §8), draft PR into claude/release-v0, result.
2026-12-12 15:20 UTC: url.mjs's 8 mutants killed (frames reversed, rate +1, no QUIC listener, alias on the bundle, src never set, progress halved, canplaythrough not heard, media-src without 'self'); docs pushed (85bcf8380). Running: the whole gate on 85bcf8380 (INGEST_BUILD=ingest/.build PYTHON=python3 REGISTRY=mirror.gcr.io/library, log /tmp/claude-0/gate.log). Next: draft PR into claude/release-v0 via gh api REST; result.
2026-12-12 15:13 UTC: built and pushed (402c1f786..96044fca7): progressive MP4 writer (fmp4.js progressive, ingest/coded-frames/mp4.mjs), demo-series.sh/series-root.sh, nginx element.conf + HTTP/3 in entrypoint (dev only), ?play=element-url, lab/element/paths/url.mjs (all claims hold), us-element-play.md §8, gate step. fmp4 progressive: 5 mutants killed. Running: url.mjs's mutants (/tmp/claude-0/mut.sh, REGISTRY=mirror.gcr.io/library). Next: mutant results into §8 and here, deploy/README + lab README lines, comment budget, gate, draft PR into claude/release-v0.
2026-12-12 14:59 UTC: plan (from reading the row, ELEMENT-LAYOUT-BUILD, H3-ARMS-DESIGN, H3-ASK-FILL-RUN). Branch claude/us-mp4-h3-build (worktree ../mp4) from release-v0 ec48c80dd. (1) A progressive (moov-first) MP4 writer, ingest/coded-frames/mp4.mjs, sharing fmp4.js's boxes, written from ID.sbnd by scripts/demo-series.sh for an 8-bit 4:2:0 view; series-root.sh copies it to <id>/clip.mp4. (2) nginx: deploy/nginx/element.conf, included only where client/view-element exists: /series/clip.mp4 and /series/<id>/clip.mp4, HTTP/3 on 443 with TLS (Alt-Svc, a bounded http3_stream_buffer_size for the abort), media-src 'self' blob:. (3) ?play=element-url: element-page sets video.src; the view's downloader wants nothing. (4) tests + mutants, headless Chromium check over nginx with HTTP/3, gate. Next: build nginx/ingest prerequisites.
2026-12-12 14:55 UTC: claimed. Next: read the brief, start the line branch claude/us-mp4-h3-build from claude/release-v0.
## Result
`claude/us-mp4-h3-build` at `ef0fbb10f`, draft PR 525 into `claude/release-v0`. Fixtures: `rules.mjs`'s synthetic 160 × 120 ramp, 24 frames,
Q 8 G 8, 4:2:0, and its HTJ2K exact series; the contract's AV1 units (`g8x20`). One 4-core cloud container, headless Chromium 158, software
decode, nginx 1.29-alpine at the image's digest on loopback. Nothing timed; no ultrasound series, no phone, no lossy path. Labels: **theory**, **derived**, **measured**.

1. **Progressive, moov first** (theory, sourced in `us-element-play.md` §8): every sample's place known at `loadedmetadata`; ~4 B a frame of tables against 108 B of fragment boxes (derived). Written by `fmp4.js` `progressive` (the init segment byte-equal to before, measured) from the bundle's own frames: `ingest/coded-frames/mp4.mjs`, called by `scripts/demo-series.sh`; `series-root.sh` serves it as `<id>/clip.mp4`.
2. **Served** (dev image only): `deploy/nginx/element.conf` (`/series/clip.mp4`, `/series/<id>/clip.mp4`), `media-src 'self' blob:`, video/mp4 `no-cache`; with TLS, HTTP/3 on UDP 443, `Alt-Svc`, `http3_stream_buffer_size 1m` (the abort's waste about the buffer plus what is in flight, theory; 1 MiB a round trip, derived). Prod's rendered config: a comment, the no-cache line, a blank line (`prod-config.diff`).
3. **`?play=element-url`**: the page sets the video's `src`; the view worker's downloader wants nothing; progress from the buffered range. `ElementSource` and the worker path untouched (`rules.mjs` holds in the gate).
4. **Measured** (`lab/element/paths/url.mjs`, in the gate): 24 samples bit-equal to the bundle's frames; exact series: exit 3, no MP4; a range 206 with its bytes; the clip over HTTP/3 (forced by flag; `Alt-Svc` alone not checked); loaded under the policy, 2.399 s, whole; frames 0, 5, 17, 23, 8 sought each show their own picture. Mutants: 8 killed there (`url-mutants.txt`), 5 in `fmp4.test.mjs`.
5. **Gate** on `ef0fbb10f`: green to the decoders' rebuild (Docker Hub refused); that step by hand through mirror.gcr.io at the same digest: committed bytes; the three absence checks OK; `check_equivalence.sh --local` with nginx 1.24 installed: equivalent. Skipped as logged (`gate.txt`). One earlier failure was this row's harness (a stale frame callback), fixed.
6. **Not done**: the abort's waste and HTTP/3 against HTTP/2 not measured (US-ELEMENT-BENCH); `Alt-Svc` assumes 443 published as 443; dev-server.py does not serve the clip.

**For the owner, in plain prose.** The browser's own video player can now play an ultrasound clip as an ordinary video file, downloaded the
way websites download video, over HTTP/3, instead of being fed frame by frame through our transport. The file is made when the series is
ingested, from exactly the same compressed frames our transport sends (checked byte for byte), so the exact images are untouched. It puts
the index of every frame at the start of the file, so the player knows where each frame is before any picture arrives; that is also smaller
than the frame-by-frame form. Only the development images carry it; production serves the same files and the same security policy as before.
Whether it is faster than our two other ways is the next measurement's question (US-ELEMENT-BENCH), and so is how much an interrupted
download wastes; I set the server so that waste stays around one megabyte at most, by theory, not yet measured.
