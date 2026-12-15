# Survey: playing, stepping and scrubbing an ultrasound cine in a browser

First round, model-led, 2026-12-15, for the owner's second round to correct and verify. No design is proposed and
nothing was run for it. It answers two questions: **(1)** the ways a browser can play, step and scrub a clip, and what
each gives; **(2)** how each way can run as its own entry, so that a comparison is fair by construction and a harness,
not a reader of the code, checks what each arm started.

**Labels.** **source**: quoted verbatim, with its URL, opened 2026-12-15 (WHATWG and W3C specifications and the browser
vendors' own pages first; MDN's browser-compat-data and caniuse for support tables, read from their repositories that
day). **project**: measured or built in this repository, with its pointer and scope (the scope is always narrower than
the claim it is tempting to make). **derived**: the step is shown. **unverified**: believed, not checked. Where the
browser data names version numbers later than a reader expects, they are what the tables said on 2026-12-15.

**Fixtures, once for the whole page.** No timed fixture is a sound breast cine. `uscine_crc1`–`3` are sound, grey,
552 × 421, 21–28 frames at 32 a second, liver; `usb_cine` (64 × 512², 25 a second) and `usb_cine_long` (515 frames)
are breast but lossy-sourced, so timing only; `ustrus_1`–`2` are prostate sweeps (`docs/FIXTURES.md`). Every
project number below is headless and software-decoded unless it says otherwise; none is a phone's on a lossy link.

## 0. What changes the picture most

1. **On an iPhone without an AV1 hardware decoder, only our own WASM decode can play the view.** Safari plays AV1 in the
   video element and in WebCodecs only with a hardware decoder (§2.3, source). So the element paths and WebCodecs are
   *additions* for some phones, never a replacement, unless the view's codec changes.
2. **An iPhone has no plain `MediaSource`**; it has `ManagedMediaSource`, which may evict what was appended at any time
   and is offered only when remote playback is disabled (§2.2, §2.3, source). The shelved fragment path built its
   `MediaSource` in a worker; whether an iPhone allows even the managed one there is unverified.
3. **With `<video src=URL>`, "each frame sent once" is the browser's choice, not ours.** HTML lets the engine discard
   buffered data and fetch it again; HTTP lets the cache keep or drop partial responses (§2.2, source). Send-once can
   be made true by construction only where our code holds the bytes (our decode, MSE fed from our cache, a `blob:`, or
   a service worker answering the element's ranges).
4. **Which frame a time shows is left to the container**, and HTML's precise seek is the only seek Chrome has (§2.1,
   source). The project found both engines frame-exact on a synthetic clip and also found a timescale that named the
   wrong frames (project). Safari is unmeasured.
5. **Hardware decode is not obviously a win at 552 × 421.** WebCodecs' own text warns that at low resolution its
   overhead "can yield decreased performance and power efficiency" (§2.4, source). The phone number that decides it
   does not exist yet.
6. **A content security policy per entry lets the browser itself refuse what an arm must not start**: workers
   (`worker-src`), WebTransport and fetches (`connect-src`), WASM compilation (`'wasm-unsafe-eval'`), the video's
   source (`media-src`) (§5.2, source). No CSP directive governs WebCodecs; Chromium's media log names every
   decoder, WebCodecs' included, with whether it is a platform (hardware) decoder (source code, read, not run).
7. **The current CSP draft blocks a WebTransport session that pins certificate hashes unless `connect-src` carries
   `'unsafe-webtransport-hashes'`** (§5.2, source). The product pins hashes; which browsers enforce this is unverified.

## 1. What is settled, and what this survey takes from the repository

* The exact frame is bit-exact lossless, checked against its XXH3-64 digest; *✓ Lossless* is the one quality claim;
  the AV1 view is labelled *AV1 view* and is `unchecked` (`docs/client/design.md` §Rules, on `claude/release-v0`).
* The view today: AV1 8-bit (4:0:0 by default; 4:2:0 when ingested with `--grey8 420`), over WebTransport, one
  unidirectional stream a frame; decoded by WebCodecs `prefer-software`, dav1d-WASM after a refusal; painted by our
  WebGL2 painter in the view worker; decoded frames held in a memory window; coded frames kept in OPFS
  (`docs/client/design.md` §What it is, `docs/glossary.md`).
* The element path, built 2026-12-08 to 12-12 and shelved, is at `ee46397bf`: `docs/design/us-element-play.md` and
  `client/view-element/` (fragments into a worker `MediaSource`; `?play=element-seek`, a clock that seeks; and
  `?play=element-url`, a progressive MP4 fetched by the video itself over HTTP/3). Its evidence: on `claude/us-element`,
  `docs/design/us-element.md`, `docs/design/us-element-exact.md` (rules E1–E7 for the exact frame over a video) and
  `docs/video-containers/evidence/element-step.md`.
* Why the comparison was not fair by construction (project, `us-element-play.md` §8 at `ee46397bf`): under
  `?play=element-url` "the view worker under it asks its downloader for nothing [...]: it still dials, for the
  painter's start and the slice painted on a pause; the exact frame keeps its own downloader." The arm also skipped the
  early dial the incumbent uses (§2.1 there), so the two arms opened differently in both directions.
* How a plan is written here (`claude/work-ledger:docs/design/plans-and-starts.md`): the question, what is settled,
  the options simplest first with a reference marked as one ("static nginx over HTTP/3 is a reference, not a
  candidate"), what rules each out, how it is checked. §6 follows that shape.

## 2. Browser facts that cut across every option

### 2.1 Which frame is shown after a seek

* **The paused element shows the frame for the position, and the format defines which frame that is** (source, HTML,
  https://html.spec.whatwg.org/multipage/media.html): "When the video element is paused [...] The video element
  represents the frame of video corresponding to the current playback position." and "Which frame in a video stream
  corresponds to a particular playback position is defined by the video stream's format." So HTML guarantees
  nothing about rounding; for ISO BMFF it is the sample whose composition interval holds the time (derived: the
  container's `stts`/`tfdt` in integer ticks against a `double` in seconds).
* **Setting `currentTime` is a precise seek; `fastSeek` is the approximate one** (source, same page): `fastSeek`
  "Seeks to near the given time as fast as possible, trading precision for speed. (To seek to a precise time, use the
  currentTime attribute.)"; only under the approximate-for-speed flag may the engine "snap to a nearby key frame".
  The spec page's compatibility box lists fastSeek as "ChromeNo" (source, same page).
* **A new seek aborts the one in flight** (source, same page): "If the element's seeking IDL attribute is true, then
  another instance of this algorithm is already running. Abort that other instance of the algorithm without waiting
  for the step that it is running to complete." For a scrub this means (derived): if seeks arrive faster than the
  engine decodes from the key frame, intermediate positions are abandoned and the picture can stay on an old frame
  until the drag slows; nothing in HTML promises a frame per drag step.
* **`seeked` waits for "decoded enough data to play back that position"** (source, same page, the seek algorithm), but
  the paint source falls back to "its previous appearance" while the frame is "not available" (source, same page). So
  `seeked` alone does not prove the frame is on screen (derived). `requestVideoFrameCallback` gives the presented
  frame's `mediaTime`, "The media presentation timestamp (PTS) in seconds of the frame presented", best effort: "we
  might not get a callback for every frame" (source, https://wicg.github.io/video-rvfc/, a WICG Draft Community Group
  Report, not a W3C standard).
* **MSE seeks decode from the key frame before the target** (source, https://w3c.github.io/media-source/ §3.15.3): "The
  media element feeds coded frames from the active track buffers into the decoders starting with the closest random
  access point before the new playback position."
* **What the project measured** (project, `element-step.md` §2 on `claude/us-element`; headless Chromium 158 and
  Firefox 155, software, one synthetic 552 × 420 clip of 64 numbered frames at G 1, 8, 16): 0 wrong frames in 6 876
  moves a browser, at frame starts and at frame middles; a step cost one rendering period at G ≤ 8 and a second period
  for about one step in five at G 16; forward and back cost alike, so "every step decodes from the key frame"; Firefox's
  `mediaTime` while playing disagreed with the pixels in about half the callbacks. And (project, `us-element-play.md` §6):
  with fragment times at 1 µs or the clip's nominal rate, "a 10-a-second clip's frames named their predecessors"; the
  fix was a timescale that is a whole number of ticks a frame. Safari: nothing measured.
* **On our own decode the frame is known by construction**: we decode the chunk we chose and paint it; no time-to-frame
  mapping exists (derived).

### 2.2 Refetch and eviction: can each frame be sent once?

* **`<video src=URL>`** fetches through Fetch, destination "video", with a byte range the engine chooses: "This value
  is implementation-defined and may rely on codec, network conditions or other heuristics" (source, HTML, as above).
  HTML allows dropping and refetching: "User agents may discard previously buffered data." and "If the user agent
  ever discards any media data and then needs to resume the network activity to obtain it again, then it must queue a
  media element task [...]" (source, same page); it also recommends, not requires, "User agents should also buffer
  recent content where possible to enable seeking to be fast." (source, same page).
* **The HTTP cache may keep ranges, or not** (source, RFC 9111 §3.3, https://www.rfc-editor.org/rfc/rfc9111.txt): "a 206
  (Partial Content) response MAY be stored as if it were an incomplete 200 (OK) response", and "A cache MAY combine these
  ranges into a single stored response". Every word is MAY: whether Chrome or Safari serves a second range from cache,
  and at what size it stops caching media, is **unverified** (Chromium's media buffering and disk cache behaviour was
  not read for this survey).
* **Because the element's fetch is a Fetch with a client, a service worker sees it** (derived from HTML's "Set
  request's client to the media element's node document's relevant settings object", source, as above, and Fetch's
  service-worker handling). Whether Safari routes media requests through a service worker in practice is
  **unverified**. A service worker answering ranges from OPFS or Cache Storage would make the network send-once
  (derived), at the cost of a second copy of the bytes in the worker's store.
* **A `blob:` URL** of a clip already downloaded once by our transport plays with no network at all (derived): the
  bytes are ours, but a Blob is whole when made, so the first picture waits for the whole clip (derived: 0.47 MB, the
  project's fragmented `usb_cine`, is 0.38 s at 10 Mbit/s and 1.9 s at 2 Mbit/s).
* **`MediaSource`** evicts only when an append needs room: the coded frame eviction algorithm runs inside the append's
  preparation (source, MSE, "Run the coded frame eviction algorithm." in the prepare append algorithm), and
  "Implementations MAY use different methods for selecting removal ranges so web applications SHOULD NOT depend on a
  specific behavior." (source, MSE §5.5.10). A whole short clip appended once stays unless the page removes it or
  detaches (derived). Nothing is refetched by the browser: if the page holds the coded frames (our OPFS cache), a
  re-append is local (derived).
* **`ManagedMediaSource`** may evict at any time (source, MSE §7): "Unlike a MediaSource, the user agent can evict content
  through the memory cleanup algorithm from its sourceBuffers [...] for any reason.", and "developers need to write
  scripts with the assumption that content is constantly and randomly being evicted". Send-once then holds only if the
  page re-appends from its own copy (derived).
* **WebCodecs and our WASM decode** never fetch: the downloader asks each frame once and the cache keeps its coded
  bytes (project, `docs/client/design.md` §Rules). What they hold decoded is ours to bound.
* **WebCodecs decoders can be closed by the browser** (source, https://w3c.github.io/webcodecs/ §11): "An inactive codec
  is any codec that does not meet the definition of an active codec" (active: progress "in the past 10 seconds"),
  and "A User Agent MUST only reclaim a codec that is either an inactive codec, a background codec, or both." A clip
  paused for over 10 s may lose its decoder; the next step then needs a new decoder and a key frame (derived; it costs
  decode time, not bytes, since the coded frames are kept). The project already records that "a hidden page loses its
  AV1 decoder" (`docs/client/design.md`).

### 2.3 AV1, containers and APIs per browser

Read 2026-12-15 from MDN browser-compat-data (`api/*.json`, https://github.com/mdn/browser-compat-data) and caniuse
(`features-json/av1.json`, https://github.com/Fyrd/caniuse), and from WebKit's release posts. "Android" Chrome mirrors
the desktop version in the data.

| | Chrome (desktop, Android) | Firefox desktop | Firefox Android | Safari macOS | Safari iOS |
| --- | --- | --- | --- | --- | --- |
| AV1 in `<video>` | yes | yes | yes | only with an AV1 hardware decoder | the same |
| `MediaSource` | yes | 42 | 41 | 8 | 13, "Exposed in Mobile Safari on iPad but not on iPhone." |
| `ManagedMediaSource` | no | no | no | 17 | 17.1 |
| MSE in a dedicated worker | 108 | no | no | 18 (MSE and MMS) | `handle`: iPad only, per the note above; MMS in a worker on iPhone unverified |
| WebCodecs `VideoDecoder` | 94 | 130 | no | 16.4; AV1 only with an AV1 hardware decoder (17.5) | the same |
| `requestVideoFrameCallback` | 83 | 132 | 132 | 15.4 | 15.4 |
| WebTransport | 97 | 114 | 114 | 26.4 | 26.4 |
| `ImageDecoder` | 94 | 133 | 133 | 27.3 | 27.3 |

Sources for the Safari cells (source): "Safari 17.0 adds support for AV1 video on devices with hardware decoding
support [...]" (https://webkit.org/blog/14445/webkit-features-in-safari-17-0/); caniuse's note on Safari's AV1:
"Supported only on devices with hardware decoder"; "WebKit for Safari 17.5 adds support for AV1 to WebCodecs when an AV1
hardware decoder is available." (https://webkit.org/blog/15383/); "Safari 17.1 now brings the new Managed Media Source
API to iPhone." and "Note that support for Managed Media Source is only available when an AirPlay source alternative is
present, or remote playback is explicitly disabled." (https://webkit.org/blog/14735/webkit-features-in-safari-17-1/);
"WebKit for Safari 18.0 adds Workers support for both Managed Media Source (MMS) and Media Source Extensions (MSE)."
(https://webkit.org/blog/15865/webkit-features-in-safari-18-0/); "Safari 26.4 adds support for WebTransport" and "When
the underlying network environment doesn't support QUIC, WebTransport can run over HTTP/2 and TCP as a fallback with the
same API." (https://webkit.org/blog/17862/webkit-features-for-safari-26-4/).

What the project adds (project, `docs/video-containers/hardware-decode.md` §4–5 at `ee46397bf`): Chrome's desktop hardware
AV1 front end refuses monochrome ("Only YUV 4:2:0 and YUV 4:4:4 are supported", read in Chromium's source); Firefox's
dav1d wrapper skips I400 pictures in the element; and (project, `us-element.md` §2) one phone's hardware decoder refused
the 4:0:0 view at flush. So every element or hardware path needs the 4:2:0 view form, which the ingest writes only when
asked (`--grey8 420`).

Containers (derived from the above and the project's build): the element plays AV1 in MP4 (`av01`, progressive or
fragmented) in every engine that plays AV1; WebM is a second container the project has not built. WebCodecs and our
WASM decode take the bare AV1 payload from our envelope: no container.

### 2.4 Hardware decode on phones

* **No API reports hardware use.** WebCodecs: `prefer-hardware` "Indicates that the User Agent SHOULD prefer hardware
  acceleration. User Agents may ignore this value for any reason." (source, WebCodecs §7.9). Media Capabilities: "The
  definition of optimal power draw for encoding or decoding is left to the user agent." (source,
  https://w3c.github.io/media-capabilities/). The project's proof is the device log (project, `us-element.md` §5).
* **Hardware is not always faster or cheaper at this size** (source, WebCodecs §7.9): "Hardware acceleration often has
  higher startup latency but more consistent throughput performance." and "For lower resolution content, the overhead
  added by hardware acceleration can yield decreased performance and power efficiency compared to purely software based
  codecs." Media Capabilities says the same: "non-hardware-accelerated codecs can be just as efficient, particularly with
  low-resolution video." (source, as above). The clips are 552 × 421 and 512 × 512 (project, `FIXTURES.md`).
* **Per path** (derived from §2.3): our WASM decode never uses the hardware; WebCodecs may on Chrome Android
  (`no-preference` or `prefer-hardware`) and does on Safari only where an AV1 decoder exists; the element uses whatever
  the engine picks, on Safari hardware only. Firefox Android has no WebCodecs, so only the element can reach its hardware.
* **Exactness of a hardware decode**: AV1 requires conforming decoders to produce identical output when film grain is
  off (source, quoted in `us-element.md` §3: "decoders shall produce output frames that are identical in all respects",
  AV1 §7.2), and the ingest disables grain (project). Whether a given phone's decoder conforms for the lossy 4:2:0 grey
  form is unmeasured on a whole clip (project, protocol A in `us-element.md` §5, not run).

## 3. The options

Each option: what it is; the frame after a seek; seek and scrub latency; hardware; support; send-once; memory; cache
control; the exact frame on pause. Latency numbers are the project's headless ones and rank nothing on a phone.

### A. Our WASM decode (dav1d) to our canvas: today's fallback, and the only path everywhere

* **Frame after a seek**: the frame we decoded; guaranteed by construction. **Step**: a paint of a held frame (one
  display period, project: "ours a median of one P (16–17 ms)", `us-element-play.md` §6) or a decode from the group's
  key frame if not held. **Scrub**: every held frame can be painted; a scrub outrunning the decode shows held frames only.
* **Hardware**: none; CPU on every phone. **Support**: every engine with WebAssembly. On an iPhone without AV1 hardware,
  the only way to show the AV1 view (§2.3).
* **Send-once**: yes, by the downloader and its cache (project). **Memory**: ours, bounded by the memory window
  (derived: a 552 × 421 8-bit frame is 232 392 B, 28 frames 6.5 MB; `usb_cine_long`'s 515 × 512² is 135 MB, inside the
  256 MiB window the design names). **Cache control**: ours (OPFS).
* **Exact frame on pause**: today's rules unchanged; the exact frame takes the slice's place (project, `design.md`).

### B. WebCodecs `VideoDecoder` to our canvas: today's default

* As A for the frame shown, the step, send-once, cache and the exact frame.
* **Decode rules** (source, WebCodecs): after `configure` or `flush`, the next chunk must be a key chunk ("If chunk.type
  is not key, throw a DataError."); outputs come "in presentation order". Reclaim after 10 s idle (§2.2).
* **Hardware**: a hint only (§2.4). The variant `prefer-hardware` with the frame drawn without `copyTo` is the project's
  "neighbour", ranked first for a phone arm in `us-element.md` §2 and never run on a phone.
* **Support**: Chrome, Firefox desktop, Safari only with AV1 hardware; not Firefox Android (§2.3). Falls back to A.
* **Memory**: a `VideoFrame` held open pins the decoder's pool: "failing to release them [...] can cause decoding to
  stall." (source, WebCodecs §4.5 note). Today each frame is copied out and closed (project).

### C. `<video src=URL>`, a progressive MP4 (the shelved `?play=element-url`)

* **Frame after a seek**: the frame for `currentTime` per the container (§2.1); frame-exact in Chromium and Firefox on
  the project's synthetic clip; unmeasured in Safari. The page learns what is shown only through
  `requestVideoFrameCallback` (best effort) or by reading pixels.
* **Step**: a seek, decoding from the key frame each time: about one period at G ≤ 8, two for 1 in 5 at G 16 (project,
  headless). **Scrub**: seeks abort each other (§2.1); no frame per drag step is promised.
* **Hardware**: the engine's; the only route to Firefox Android's hardware and to Safari's (§2.4).
* **Support**: every engine that plays AV1 in MP4; Safari only with AV1 hardware (§2.3).
* **Send-once**: not guaranteed (§2.2). The project saw the server keep sending after an aborted range ("nginx logged
  5.9 MB sent past the page's read on an aborted range", `us-element-play.md` §8, project). **Cache control**: HTTP
  headers only (`Cache-Control`, validators); the engine decides what it buffers.
* **Transport**: the browser's own HTTP stack, not our WebTransport. HTTP/3 is learned, not assumed: "An HTTP origin can
  advertise the availability of an equivalent HTTP/3 endpoint via the Alt-Svc HTTP response header field"
  (source, RFC 9114 §3.1.1, https://www.rfc-editor.org/rfc/rfc9114.txt); a DNS HTTPS record can say it before the
  first connection (source, RFC 9460's example "@ 7200 IN HTTPS 1 . alpn=h3", https://www.rfc-editor.org/rfc/rfc9460.txt).
  So a first visit may fetch the clip over TCP (derived); the project's check forced QUIC with a flag and left "that
  `Alt-Svc` alone moves a first visit to HTTP/3" unchecked (project, `us-element-play.md` §8).
* **Memory**: the engine's; unmeasured on a phone.
* **Exact frame on pause**: a canvas over the paused video, under rules E1–E7 (project, `us-element-exact.md`): the
  claim only while paused, on a frame the page sought or settled. While playing, nothing is checked. The exact frame
  needs a transport: today our WebTransport downloader, which is why the arm still dialled; a plain HTTP fetch of the
  exact frame would let this arm open no WebTransport at all (derived; not built, a question for the owner, §8).

### C′. `<video src=blob:>`, the clip downloaded once by our transport

* As C for the frame, the step, the scrub, the hardware and support. **Send-once**: yes, by construction (derived).
  **First picture**: after the whole clip (§2.2). **Memory**: the Blob plus the engine's buffers (unverified how
  engines map a Blob). Simple, and a fair way to separate "the element as a player" from "the element as a downloader".

### C″. `<video src=URL>` with a service worker answering the ranges

* As C, with send-once restored if the worker answers from its store (derived, §2.2); Safari's routing of media requests
  through a service worker is unverified. Adds a worker and a second copy of the bytes; listed for completeness.

### D. `MediaSource` fed fragments from our transport (the shelved `?play=element`), `ManagedMediaSource` on Safari

* **Frame after a seek**: as C (project: built, frame-exact headless). Fragments must start each group at its key frame;
  MSE drops a non-key frame after a gap: "If the coded frame is not a random access point, then drop the coded frame"
  (source, MSE coded frame processing).
* **Step and scrub**: as C, the decode from the key frame on every seek (source, MSE §3.15.3; project).
* **Hardware and support**: as C, minus Safari on iPhone unless `ManagedMediaSource` is used with remote playback
  disabled (source, §2.3); in a worker only on Chrome 108+ and Safari 18+, not Firefox (§2.3).
* **Send-once**: yes over the network, the bytes ours (derived, §2.2); under `ManagedMediaSource`, re-append from our
  copy after an eviction. **Memory**: coded clip in the `SourceBuffer` plus the engine's decoded pool.
* **Cost** (project, `us-element-play.md` §3): an fMP4 writer, a group buffer, a second picture path on the page with
  its own state (E1–E7), "the largest single piece of page logic after the viewer".
* **Exact frame on pause**: as C.

### E. The element played by seeks (the shelved `?play=element-seek`, a demo arm)

* The video never plays; a page clock seeks each period. Every frame is a seek from the key frame (project,
  `us-element-play.md` §7), so it pays C's step cost on every cine frame, and a frame whose seek is still in flight is
  skipped. A demonstration of the cost, not a candidate (project, its own words: "not as a candidate of its own").

### F. Others found, each with why it is not ranked higher

* **The exact series only, played as a cine** (the product's `?delivery=exact`): every frame lossless and checked, no
  lossy view. Bytes: the view is "0.10–0.28 of HTJ2K's bytes" on the measured series (project,
  `docs/client/evidence/optimal-quality-bytes.md`; not measured on an ultrasound clip), so the fill is 4–10 times
  longer (derived). It is the floor every view must beat on fill and the ceiling on exactness: the natural reference arm.
* **WebCodecs frames drawn by the video element** (`MediaStreamTrackGenerator`, Chrome 94; `VideoTrackGenerator`, Safari
  18, worker; neither in Firefox: source, browser-compat-data): a live track, so no seek or timeline; it moves only the
  compositing. No gain over B found.
* **`ImageDecoder` over an AV1 image sequence (AVIF)**: addresses a frame by index, not time ("Let encodedFrame be the
  encoded frame identified by frameIndex", source, WebCodecs §10.2), which removes §2.1's rounding question. Whether
  engines decode AVIF sequences there, how a non-key index is reached, and whether any engine uses hardware: all
  **unverified**. Needs a second container written by the ingest.
* **Safari's native HLS** (`<video src=…m3u8>`): the iPhone's oldest streaming path; whether it carries AV1 in fMP4 was
  not checked (**unverified**); it would inherit C's send-once and seek properties.
* **Drawing the `VideoFrame` by WebGL2 or WebGPU** instead of `copyTo`: a variant of B, surveyed and measured headless in
  `us-element.md` §2 (project); not repeated here.

### Summary table

| | frame after a seek | step, paused (headless, project) | scrub | phone hardware | iPhone without AV1 hardware | send-once | exact frame on pause |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A WASM | by construction | one period from memory | every held frame | never | plays | yes | today's rules |
| B WebCodecs | by construction | one period from memory | every held frame | a hint; Safari only with it | no (falls to A) | yes | today's rules |
| C src=URL | container's mapping; frame-exact headless in two engines | a key-frame decode a step | seeks abort each other | engine's choice | no | browser's choice | canvas over video, E1–E7 |
| C′ blob | as C | as C | as C | as C | no | yes | as C |
| D MSE / MMS | as C | as C | as C | as C | MMS only, remote playback off | yes, re-append from our copy | as C |
| E seeks | as C | as C, every cine frame | as C | as C | no | as D | as C |
| exact only | by construction | one period from memory | every held frame | n/a (HTJ2K in WASM) | plays | yes | every frame exact |

## 4. The exact frame on pause, across options

* **A, B and exact-only**: one picture path; the exact frame replaces the view's frame in the store; the frame on screen
  is known because we painted it (project, `design.md` §Rules).
* **C, C′, D, E**: two picture paths. The page must know which frame the paused video shows (rVFC's `mediaTime`, exact
  when paused in the project's headless runs; the seek target if the page made the seek), then raise a canvas over it.
  The video's own picture is never checkable: "The video element never hands back samples" (project,
  `hardware-decode.md` §1); a paused frame can be read only after the engine's colour conversion, 8-bit RGB (project:
  exact for full-range 4:2:0 grey with neutral chroma, headless). Rules E1–E7 cover pauses the page did not start (media
  keys, the clip's end, the page's own load), Picture-in-Picture and full screen (project, `us-element-exact.md` §3;
  E5 and E7's reopen not checked).
* **What it costs the reader** (project, `us-element-play.md` §2.4): on the element, window and level at full depth only
  while paused, and the frame check only on the exact frame.

## 5. Separation: each approach as its own entry, checked by a harness

### 5.1 Why one page with a switch cannot be fair by construction

A switch inside one page shares the page's opening: its scripts, its early dial, its workers and its sessions. Under the
shelved `?play=element-url` the view worker still started and dialled (project, §1 above), and under `?play=element` the
early dial was skipped (project, `us-element-play.md` §2.1). Each difference was visible only by reading the code. A
fair comparison needs each arm's opening to be what that arm alone requires, and a check that does not read code.

### 5.2 What the browser can enforce per entry (source)

A content security policy per entry document turns "the arm did not start X" into "the arm could not start X":

* `worker-src`: "The worker-src directive restricts the URLs which may be loaded as a Worker, SharedWorker, or
  ServiceWorker." (source, CSP3 editor's draft, https://w3c.github.io/webappsec-csp/ §6.2.2).
* `connect-src` governs fetches, WebSocket and WebTransport ("If request's mode is "webtransport" and request's
  WebTransport-hash list is not empty: If source list contains [...] "'unsafe-webtransport-hashes'", return "Allowed".
  Return "Blocked"." source, same, §6.1.2.1). So an arm whose policy names no WebTransport origin cannot open a session;
  and, per this draft, the product's certificate-hash session needs that keyword wherever `connect-src` is set (whether
  engines enforce this today is **unverified**).
* WASM: "The following WebAssembly execution sinks are gated on the "wasm-unsafe-eval" or the "unsafe-eval" source
  expressions: new WebAssembly.Module() WebAssembly.compile() [...] WebAssembly.instantiateStreaming()" (source, same,
  §6.1.10). An arm without it cannot instantiate dav1d.
* `media-src`: "restricts the URLs from which video, audio, and associated text track resources may be loaded" (source,
  same, §6.1.8).
* Not governed by any directive: WebCodecs decoders, `MediaSource` creation, OPFS. Those must be observed (5.3).
* A blocked attempt raises a violation the page and a report endpoint can count (CSP's `securitypolicyviolation` and
  reporting; **unverified** here which engines report violations from inside workers).

Storage is per origin: "A storage key is a tuple consisting of an origin" (source, https://storage.spec.whatwg.org/). So
arms on distinct origins (ports or hosts) do not share OPFS, service workers or Cache Storage (derived). The HTTP cache
and connection pools are partitioned by site, "A network partition key is a tuple consisting of a site and null or an
implementation-defined value" (source, https://fetch.spec.whatwg.org/ §2.7), so distinct ports on one host still share a
partition (derived); a fresh browser profile per run, as the project's phone harness already uses, removes that.

### 5.3 What a harness can observe, per arm

| what | how, Chromium (Chrome desktop and Android, over DevTools) | how, elsewhere |
| --- | --- | --- |
| workers started | `Target.setAutoAttach`: "Controls whether to automatically attach to new targets which are considered to be directly related to this one (for example, iframes or workers)." (source, the DevTools protocol, https://chromedevtools.github.io/devtools-protocol/) | WebDriver BiDi's realms (**unverified** per engine); CSP refusal (5.2) |
| WebTransport sessions | `Network.webTransportCreated`, "Fired upon WebTransport creation." with its URL, and `webTransportClosed` (source, same) | the server's own session log (always) |
| HTTP requests and bytes | `Network.loadingFinished.encodedDataLength`, "Total number of bytes received for this request." (source, same); NetLog, "an event logging mechanism for Chrome's network stack", enabled by `--log-net-log=FILENAME` (source, https://www.chromium.org/developers/design-documents/network-stack/netlog/) | the server's access log, bytes per request (always) |
| decoders, and hardware or not | the `Media` domain, "This domain allows detailed inspection of media elements." (source, the protocol; experimental); Chromium's media log carries `kVideoDecoderName` and `kIsPlatformVideoDecoder`, "Whether this decoder is using hardware accelerated decoding." (source code, `media/base/media_log_properties.h`), and WebCodecs' `VideoDecoder` sets both (source code, `third_party/blink/renderer/modules/webcodecs/video_decoder.cc` `UpdateDecoderLog`). That WebCodecs decoders reach the DevTools `Media` domain was not run (**unverified**) | the device log, as the project's phone protocol already reads (project, `us-element.md` §5) |
| WASM instantiated | CSP (5.2); or the page's own count of modules fetched (Network) | the same |

**The server is the referee for bytes.** Whatever the browser reports, each server can count, per run, the application
bytes it sent for each frame and each range; send-once is then "bytes sent ÷ the clip's bytes" with every repeat listed
(derived). QUIC's retransmissions sit below that count and are not repeats in this sense (derived).

**A manifest per arm, checked, not read.** Each arm declares what it may start (workers by script URL, sessions by
origin and protocol, decoders by name, WASM yes or no, bytes at most the clip's plus its headers); the harness compares
what it observed with the manifest and voids the run on any difference (derived; the project's own rule "Mutate every
new test" then asks for planted extras: an arm made to start one extra worker, one extra session, one WASM module, one
re-range, each of which must void its run before the cell counts).

### 5.4 Ways to separate, simplest first

1. **A fresh profile per run and the same page with a switch** (today's shape): fair only by reading code. Ruled out
   by 5.1.
2. **One entry document per arm**, each with its own static import graph and its own CSP; shared leaf modules allowed
   (the transport, the decoders, the painter) where the arm uses them. Enforced by 5.2, observed by 5.3.
3. **2, plus a distinct origin per arm**: separates storage and service workers (5.2). Costs a port or host per arm in the
   lab.
4. **2 or 3, plus the reference served by a plain static server** (the plans' "static nginx over HTTP/3"), so the URL arm
   never touches the product's servers except for the exact frame (or not at all, if the exact frame moves to HTTP).

## 6. The options simplest first, what rules each out, what decides

The reference arm is marked as one; the control is the release as it is.

| # | option | what would rule it out | status |
| --- | --- | --- | --- |
| ref | the exact series only as a cine (`?delivery=exact`) | nothing: it is the floor on fill and the ceiling on exactness | built |
| 0 | **control**: the release, WebTransport, WebCodecs `prefer-software` then dav1d, our canvas | n/a | built |
| 1 | C, `<video src=URL>` | a repeat in the server's bytes on a lossy link (send-once), or a wrong frame after a seek in any engine in scope, or no AV1 playback on the phones in scope (iPhone without AV1 hardware) | built, shelved |
| 2 | C′, `<video src=blob:>` after our download | a first picture slower than the control by more than the owner accepts (it waits for the whole clip) | not built |
| 3 | B with `prefer-hardware` (the "neighbour") | the phone's decoder not exact on the 4:2:0 lossy form, or slower than software at 552 × 421 | not built as an arm |
| 4 | D, MSE (MMS on Safari) fed from our transport | the page logic's cost against a gain over 1 that does not show on a phone; on iPhone, MMS refused in a worker or with our remote-playback setting | built, shelved |
| 5 | C″, a service worker under C | Safari not routing media through it | not built |
| – | E, play by seeks | its own definition: a demo of the seek's cost | built, demo |

**What would decide** (a measurement for the owner to weigh, not pre-registered here):

* **Arms**, each its own entry (5.4 item 2 or 3) with its manifest checked: the control; option 1 served by the reference
  static server; option 2; and an A/A arm (the control twice) whose difference sets the noise. Option 3 only where the
  device log names a hardware AV1 decoder.
* **Measures**, one per row: first picture from navigation; fill complete (every frame resident: the store's count, or
  `buffered` covering the clip); application bytes sent ÷ clip bytes, from the server; paused step, input to the frame
  presented, forward and back, at G 8 and G 16; a scripted scrub: frames presented during the drag and time to settle
  after it; cine frames on time over three loops; the exact frame's press to *✓ Lossless*; CPU and memory (the
  project's cell C method, `us-element.md` §5.1); the decoder used, from the device log. Latency or throughput per
  measure, not both (CLAUDE.md).
* **Conditions**: phones only for verdicts; Chrome on Android with and without an AV1 hardware decoder; Safari on iPhone
  with and without one (where an arm cannot play, the row says so: that is a result); Firefox on Android. Links: a clean
  Wi-Fi and a lossy profile (loss and delay named before the run). A fresh browser a run, arms interleaved in mirrored
  order, the warm phone's saturation named (CLAUDE.md §Measurement).
* **Fixtures it needs**: today `uscine_crc1`–`3` (sound, but 21–28 frames: a fill of under a second at 32 a second, too
  short to separate fill strategies) and `usb_cine_long` (breast, 515 frames, lossy-sourced: timing only). Missing, and
  needed for a verdict on breast ultrasound: a sound breast cine of a clinical length and matrix, both unknown to this
  survey (§8 question 6). Every form in 4:2:0 for the element and hardware arms, the 4:0:0 default for the control as
  released, and a note of which form each row ran.

## 7. What I could not settle

* Whether Chrome and Safari refetch a progressive MP4's ranges after their own eviction, and at what clip size (§2.2).
* Whether Safari routes the video element's requests through a service worker (§2.2, C″).
* Whether Safari's element is frame-exact after a `currentTime` seek, and how accurate its `mediaTime` is (§2.1).
* Whether `ManagedMediaSource` can be made in a dedicated worker on an iPhone (§2.3).
* Whether a phone's hardware AV1 decoder decodes the lossy 4:2:0 grey view bit-exactly over a whole clip, and whether it
  is faster than software at 552 × 421 (§2.4).
* Whether a first visit fetches the MP4 over HTTP/3 without a DNS HTTPS record (§3 C).
* How often a paused WebCodecs decoder is reclaimed on a phone, and what the first step after it costs (§2.2).
* Whether engines enforce `'unsafe-webtransport-hashes'` today, which would block the product under any `connect-src`
  that lacks it (§5.2).
* Whether `ImageDecoder` decodes AVIF sequences by index in each engine, and Safari HLS with AV1 (§3 F).
* Whether WebCodecs decoders appear in the DevTools `Media` domain (§5.3).

## 8. Questions for the owner

1. Is Safari on iPhone in V0's scope? If it is, the AV1 view on an iPhone without AV1 hardware has one path, our WASM
   decode: does that end the search for a replacement and turn the element into an addition for some phones?
2. What does "each frame sent once" bind: the network for a session, for a device, or for ever? A browser's eviction and
   refetch under `<video src=URL>` is allowed by HTML; is a re-read from our own OPFS copy acceptable where the network
   is not touched?
3. May the exact frame be fetched over plain HTTP on the URL arm, so that arm opens no WebTransport session at all?
4. Is hardware decode a goal in itself, or only where a phone measures it faster or cheaper? (The standards warn that at
   low resolution it may be neither.)
5. Which phones and browsers make up the population that matters, and what share of them has an AV1 hardware decoder?
6. Can a sound breast ultrasound cine of clinical length be obtained as a fixture, and what are its typical frame count,
   matrix and rate?
7. Must a scrub show every frame it passes, or is the frame under the finger when it stops enough?
8. Colour ultrasound (Doppler) is refused by the view today: in scope for the cine or not?
9. For the comparison, is an origin per arm acceptable in the lab (and only there)?
