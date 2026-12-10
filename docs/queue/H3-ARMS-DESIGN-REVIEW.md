state: done
started: 2026-12-10 13:16 UTC
heartbeat: 2026-12-10 13:19 UTC
by: Wb574Yt8
outputs: findings in this file; docs/lines/transport.md on claude/h3-arms-design 33c60c4a4; read claude/h3-arms-design aec46747b (docs/transport/delivery-prior-art.md §8 re-read, §8.1) against the row's brief; fix rows H3-ARMS-DESIGN-FIX and H3-ARMS-DESIGN-FIX-REVIEW appended to docs/queue-2026-12-09.md. Nothing built, nothing run against the host, no PR, nothing merged.
## Resume
2026-12-10 13:19 UTC: done. Next: H3-ARMS-DESIGN-FIX (a session other than a1o32ZZY and Wb574Yt8 for its review), then H3-HOST-BUILD once the fix's review has no blocker open.
## Sources checked (2026-12-10, this session)

nginx at tag `release-1.29.8` (raw files from the public nginx/nginx repository), each quote the design makes, verbatim:

* `src/event/quic/ngx_event_quic.c`: `qc->congestion.window = ngx_min(10 * NGX_QUIC_MIN_INITIAL_SIZE, ngx_max(2 * NGX_QUIC_MIN_INITIAL_SIZE, 14720));` = 12 000 B (**derived**, 1 200 B minimum initial size). Confirmed.
* `src/event/quic/ngx_event_quic_ack.c`: `#define NGX_QUIC_CUBIC_BETA 7`; `ngx_quic_congestion_idle` with "RFC 9438, 5.8. Behavior for Application-Limited Flows" (the window kept, `cg->k` shifted by the idle time). Confirmed.
* `docs/xml/nginx/changes.xml`, `<changes ver="1.27.5" date="2025-04-16">`: "CUBIC congestion control in QUIC connections." Confirmed (the design cites `CHANGES`, the same entry).
* `src/event/quic/ngx_event_quic_streams.c`: `flow = qs->acked + qc->conf->stream_buffer_size - qs->sent;`; `src/http/v3/ngx_http_v3_module.c`: the default `65536` and `ngx_conf_merge_value(conf->quic.gso_enabled, prev->quic.gso_enabled, 0);`. Confirmed.
* No "pacing" or "pacer" under `src/event/quic/`; no "priority" or "urgency" in `src/http/v3/ngx_http_v3_{module,filter_module,request,parse}.c`. Confirmed (these files only).
* `server/src/transport/origin.rs` on `claude/release-v0`: `Origins::SameHost` compares the host only, any port. Confirmed. `docs/design/lab-host.md`: TCP and UDP 4434 accepted at the host. Confirmed. `deploy/Containerfile`: `nginx:1.29-alpine@sha256:5616…` is the web stage. Confirmed.
* Not checked here: the Chromium quotes (`quic_context.cc`, `http_stream_factory_job_controller.cc`, `network_switch_list.h`) at either tag; nginx's official image listing `--with-http_v3_module` (the design's `nginx -V` stop covers it).

## Findings

**B1 (blocker): the fill cells' readings do not start at the same point in W and S.** The page is served by S
(`https://<name>:4434/h3/`), so every S check's first request rides a connection already up; W's session is dialled in the
check. The readings are "first byte asked → every frame in hand" (C1f), "first byte asked → frame 15 in hand; frame 0 in
hand" (C2r, C2f), with no statement of whether W's clock starts at `new WebTransport` or at the ask on a ready session, and
the design's own C2r reason says W's includes it: "frame 0 sooner by the dial S's page connection already paid (the page's
origin up)". A dial is 3.03 round trips to a ready session (the design's C0 row, `docs/ARCHITECTURE.md`): 0.34-0.60 s at
114-197 ms (**derived**), against a C2r fill of about 5.8 s (34 MB at 47 Mbit/s, **derived**), so 6-10 % in S's favour, three to
five times the 2 % noise floor and as wide as the whole predicted band ×1.00-1.10; in C1f, a few hundred kB, the dial is most
of the reading. The comparison is then dial-plus-fill against fill, not like for like. Fix: every fill and frame-0 reading
starts at the ask on a ready transport in both arms (W after `ready` resolves, S on the page's connection), the dial measured
only in C0; or both arms cold. The C2r frame-0 prediction and its reason rewritten before any row, its old text kept with a
dated line.

**B2 (blocker): the element cell's protocol check can pass with no reading.** The brief: "Every reading in an HTTP/3 cell
checks the protocol each request actually used (Resource Timing's `nextHopProtocol` = `h3`, or the net log for the
element's media requests) and a cell whose requests fell back to TCP is reported as such, never as HTTP/3." The design
checks `nextHopProtocol` only, and allows for C1e that "Chromium 141 records none for media"; then the rule "a check with one
not `h3` is void" passes on an empty set. Fix: C1e reads the media requests' protocol from the browser's net log
(`--log-net-log`, each URL request's QUIC session), or a C1e check with no protocol reading for every media request is void;
said in §8.1.

**m1: the MP4's `moov` position is not stated** (the brief: "the file's `moov` position stated"). A fragmented MP4 from
`client/decode/fmp4.js` puts `moov` (the init segment) first; say so, and its byte size, in §8.1's Content.

**m2: C1e may never reach "the file's last byte".** Chromium's media loader reads ahead by its own heuristics with
`preload="auto"` on a paused element (**theory**, not checked here); the design's `buffered` fallback has no timeout. State a
limit (say 30 s) after which the check is void with the reason, and record the requests' ranges.

**m3: S's frame timing needs an incremental read.** For C2r and C2f "frame N in hand" on S needs the body read as a stream
(`response.body.getReader()`) with each frame stamped as its last byte arrives, not `arrayBuffer()` then split; and the
SHA-256 check off the clock in both arms. One sentence in §8.1.

**m4: C1x's warm connection is not defined.** C2a names its check (1 s after C2r's fill, in the same W and S-range checks);
C1x says "on a warm connection 1 s idle" without which transfer warmed it, for S or W. Name it (e.g. 1 s after C1f's fill, in
the same W and S-fetch checks).

**m5: AV1 in MP4 on the runner's browser is assumed.** Playwright's Chromium `141.0.7390.37` headless: `<video>` with
`av01` in MP4 is expected to play (open-source Chromium carries dav1d and MP4 for open codecs; **theory**, not checked here).
The build should check `canPlayType('video/mp4; codecs="av01.0.08M.08"')` (the coding's real string) first and drop C1e
with the reason if not.

**n1: bytes per run.** About 17 rounds × 4 fills × 34 MB ≈ 2.3 GB of egress a run, 4.6 GB for two (**derived**): state it
beside the host minutes.

**n2: S's buffer memory.** At 4 MiB a stream, C2f's 16 streams may hold up to 64 MiB of unacknowledged data in nginx
(**derived** from the flow line); `max_frames` scales with it (`ngx_event_quic.c`: `(max_concurrent_streams_uni +
max_concurrent_streams_bidi) * conf->stream_buffer_size / 2000`). Fits the host's ~1 GB; one line.

**What holds** (read and agreed): the same bytes in every arm with per-frame hashes; S matched to W's controller family and
initial window by construction, the differences (pacing, idle, priorities) named and verified above; the stream credit tuned
with its derivation; the browser on HTTP/3 by a forcing flag with each resource's protocol recorded; the port (4434, refused
while taken; the Alt-Svc port rule explains why not 443 → 4434); predictions per cell written before any row, labelled
theory; the rule fixed with its noise floor, both runs to agree, voids defined; the order interleaved (Williams, rotated);
about 40 host minutes under HOST-LOCK, within the program's host time to 12-11 18:00 if H3-HOST-RUN starts by about 12-11 17:00;
G left out with a reason; never-claimed list complete. Fixtures: `dbts_b1` (one DBT volume), `usb_cine` (64 frames,
lossy-sourced), one path at about 53 Mbit/s, GitHub-hosted runners (4 vCPU, Chromium 141).

## Result
1. Two blockers: B1, W's fill readings include a dial S's never pays (the page is S's, its connection up), 6-10 % at C2r (**derived**), over the 2 % floor; B2, the element cell's HTTP/3 check can pass empty (Resource Timing may record no media request; the brief's net-log route not taken).
2. Minor: m1 `moov` position unstated (brief asked); m2 the element read has no timeout; m3 S's frames need a streamed read, hashing off the clock; m4 C1x's warm connection undefined; m5 AV1-in-MP4 playback on the runner's Chromium assumed. Notes: n1 egress ~2.3 GB a run, n2 nginx buffer memory up to 64 MiB.
3. Verified at nginx `release-1.29.8`: the 12 000 B initial window, CUBIC (1.27.5), the idle rule, no pacer, no priorities, the 64 KiB stream credit and its flow line, GSO off by default. Chromium quotes not re-checked.
4. Everything else holds: same bytes, matched controller and window, predictions before rows, the rule, interleaving, ~40 host minutes.
5. Fix rows appended: H3-ARMS-DESIGN-FIX, H3-ARMS-DESIGN-FIX-REVIEW. H3-HOST-BUILD waits for the fix's review.

**For the owner, in plain words**: the test plan for "is plain HTTP/3 as good as our transport" is sound in its choice of opponent and its fairness on the server side: I checked nginx's own source, and it really does start with the same first burst and use the same family of congestion control as ours, so the race is about how each sends, not about settings. Two things must change before it is built. First, the test page is loaded from nginx, so nginx's connection is already open when the clock starts, while ours has to connect inside the timed part; that alone would hand nginx a 6-10 % head start, more than the differences the test is looking for. Both sides must start the clock with their connection already open. Second, for the video-element cell, the plan's way of confirming the browser really used HTTP/3 may come back empty, which would let a fallback pass unnoticed; it must use the browser's network log instead. A short fix row does both, a second reviewer checks it, then the build goes ahead. Nothing for you to decide.
