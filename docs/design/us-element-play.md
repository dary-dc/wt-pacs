# Element playback in the product: how an ultrasound clip would play through the video element

**State: shelved 2026-12-15 by the owner.** Its code left the release in `fda592905` (the clip by URL) and `040f763a1` (the element
view); the design and its checks below are recorded as they were at `ee46397bf`, where the code stays readable (`git show ee46397bf:<path>`).
It returns only through the theory analysis of the next approaches.

Built 2026-12-08 behind `?play=element`, off by default (§6); the design was written the same day by the queue row US-ELEMENT-DESIGN, from the view API as it stands on
`claude/release-v0` at `4c07d34da` (`client/view/`, `client/viewer/viewer.js`, `client/transport/`). Element playback is a
**candidate** for the ultrasound clip's view, our path the incumbent (the owner, 2026-12-07); this page says how the candidate
would sit in the product so that protocol C (`claude/us-element:docs/design/us-element.md` §7) can race the two in one
harness. Every claim is labelled **source** (quoted), **read** (from the code at that commit), **derived** or **theory**.
Its companions, both on `claude/us-element` at `9bd60e329` and not yet on this branch: `docs/design/us-element.md` (what each
path gives and loses, the standards, the protocols) and `docs/design/us-element-exact.md` (the exact frame on the element: the
rules E1 to E7 used below). Below they are `us-element.md` and `us-element-exact.md`.

## 1. What it is, in one picture

Today (**read**): the downloader decodes, the view worker holds decoded frames in its window and paints them on its own clock,
and the page only sends intents.

```text
                  page (viewer.js, view.js)         view worker (view-worker.js)               downloader (worker)
today             intents ─────────────────────────▶ controller ─ store (decoded) ─ painter ─▶ <canvas>
                                                       ▲ decoded frames ◀────────────────────── decode ◀─ wire

with the element  <video> ◀── srcObject handle ───── MediaSource ◀─ fragments ◀─ fMP4 writer ◀─ coded frames ◀─ wire
                  <canvas> over it ◀────────────────── painter ◀─ the exact frame (HTJ2K, checked) ◀─ exact downloader
                  the video's events and frame        ▲
                  callbacks ── canvas intents ───────┘
```

**Who owns what with the element selected.** The engine owns the decode, the conversion to RGB, the clock and the drawing of the
playing clip. The downloader owns the bytes, as today, but hands them over coded. The view worker owns the fragmenting, the
`MediaSource`, the exact frame and the canvas's paint. The page owns the `<video>` (it must: a worker has no DOM), reads its
events and frame callbacks, and decides when the canvas shows or hides, by rules E1 to E7.

**In plain words.** Today we decode every frame ourselves and paint it; with the element, the browser's own video player decodes
and draws the playing clip, which can reach the phone's video chip with no copy through our code. What we give up is seeing the
frames: the player never hands them back, so we cannot check them, nor apply window and level at full depth while it plays. So
whenever the clip stands still, a canvas of ours covers the video, and that canvas is where the exact frame and every check live.

## 2. How each part would work

### 2.1 The switch, per series

`?play=element` on the page asks for it; off by default. (`?view=` is taken: any value but `worker` is refused, **read**,
`viewer.js`.) It is honoured only for a series that qualifies, decided once, before the downloader starts, from the metadata:

* the series is an optimal-quality pair's view (`meta.lossy`), coded AV1, ultrasound;
* its sequence header (below) says 8-bit 4:2:0, the form the element plays (the ingest's default `--grey8 400` does not
  qualify: the phone's chip refused 4:0:0, **measured**, `us-element.md` §2);
* `MediaSource.isTypeSupported` accepts the `av01` codec string built from that header;
* `MediaSource.canConstructInDedicatedWorker` is true: "This attribute enables main thread and dedicated worker feature
  detection of support for creating and using a MediaSource object in a dedicated worker" (**source**, MSE,
  https://w3c.github.io/media-source/ §3.6, opened 2026-12-08).

A series that does not qualify runs the incumbent, and the status line says why (`element not used: <reason>`). There is no
fall-back during a session: a decided path stays (§4, *Open*).

**The sequence header comes with the metadata** (form M of `docs/video-containers/evidence/fmp4-wt.md` §4, on
`claude/us-element` at `9bd60e329`, recommended there: the init segment appended before the first frame, under 8 ms sooner on the LTE form,
headless). Without it the switch could not be decided before the first frame, because the downloader's mode (decode or not) is
chosen at its start (**read**, `consumer.js` `refuseUnstartable`, `downloader.js` `inHand`). So the ingest writes the series'
13-byte sequence header into the view's metadata (one field, the envelopes untouched: no wire change). A view without the field
never qualifies.

**A dialling link opens without its early dial when the switch is asked** (*added 2026-12-08 by the design's review*). The list
makes a dialling link for every AV1 view it serves with a port (**read**, `client/viewer/list.js` `dialFields`), and on such a link
the page starts the downloader, decoding, from the link's six fields before the metadata lands (**read**, `viewer.js` `dialEarly`,
`view.js` `View.dial`, `dial-link.js`): the ultrasound views this switch targets are opened that way, and the metadata, the
header with it, comes after the downloader's mode is fixed. So with `?play=element` the page skips the early dial and opens as a
plain link: the metadata first, the switch decided, then the downloader started in the mode it names. The element so gives up
the dial's head start (`docs/client/evidence/open-dial-first.md`); a race between the two arms opens both the same way, as a lab's
pinned transport already does (no early dial when the lab names the transport, **read**, `viewer.js`). To keep the dial, the link
would carry the 13-byte header as a seventh field, checked against the metadata as the six are (§4, *Open*).

### 2.2 The frames: downloader to `MediaSource`

* **The downloader runs undecoded** for the view series: `decode: false` already exists and hands each frame over as its coded
  bytes with `decoded: false`, and starts no decoder (**read**, `downloader.js` `inHand`, `start`'s decoder count). Nothing new
  in the downloader.
* **The want is the whole clip, in order, in whole groups**: no memory window, because the view worker holds no decoded view
  frame; the coded clip sits in the `SourceBuffer` (the three clips are 4.7 to 6.2 MiB decoded, far less coded: **derived**).
* **The fMP4 writer** moves from `lab/element/fmp4/fmp4.js` (on `claude/us-element` at `9bd60e329`; 92 lines, using the client's own sequence-header parser) into
  `client/decode/`: an init segment from the header, with a full-range `colr` box when the stream is full range (the ingest's
  4:2:0 grey is: **read**, `ingest.py` `XCOLORRANGE=FULL`; Chromium plays it right only so, `us-element.md` §2), then one
  `moof` + `mdat` a frame, timed at the clip's frame period so `playbackRate` stays 1.
* **Append order.** A group is appended only whole and in decode order, its key frame first; groups in any order, each fragment
  placed by its own `tfdt`. MSE drops what does not start at a key frame after a gap: "If the coded frame is not a random access
  point, then drop the coded frame" (**source**, MSE, the coded frame processing). Out-of-order arrivals wait in the view worker
  until their group is whole (coded bytes, a group at most).
* **`MediaSource` in the view worker**, its `handle` posted to the page, which sets it as the video's `srcObject` (**source**,
  `us-element.md` §3: "a handle useful for attachment of a dedicated worker MediaSource object to an HTMLMediaElement via
  srcObject"). The coded frames then never reach the page, as decoded ones never do today.

### 2.3 The page: the video, the canvas, the clock

* **The video** sits in the view's box under the canvas: `playsinline`, `disablePictureInPicture`, `loop`, `muted`, no
  `controls`, never the full-screen element (E5). Its pose (fit, zoom, pan, rotation, flips) is a CSS transform computed from
  the same pose the painter uses, so the paused canvas and the playing video line up (**theory**: the build compares the paused
  video's picture with the canvas's, pixel for pixel, at each pose).
* **The canvas** over the video is the view worker's, as today, opaque (`alpha: false`), shown and hidden by the page. It is drawn before it
  is shown, always (E2's reveal order): the page asks the worker to draw and shows it on the reply.
  *Built 2026-12-08, simpler than E2's hide:* the canvas is **up whenever the video is paused** and down only while it plays (E4's play:
  it leaves on the first frame presented past the play), as §1 and §2.4 already say. So no paused callback hides it; at each paused
  callback for the frame under the hand, and at every pause (E4, E6), the canvas is drawn with that frame and stays. When it rises
  from down (a pause), it rises a rendering step after the worker's reply, the review's D1 (**theory**: the reply can precede the
  picture's reaching the page).
* **What the canvas holds**: the frame under the hand, as the exact frame once checked, else the paused video's own picture,
  taken as a `VideoFrame` from the video in its frame callback and transferred to the worker (E2). So the painter learns one new
  input, a `VideoFrame` uploaded by WebGL2 `texSubImage2D` and closed after the draw (**source**, `us-element-exact.md` E2).
  *Built 2026-12-08 otherwise, the review's D2:* the worker copies the frame's luma plane out (`VideoFrame.copyTo`, or the red of an
  RGB readback) as the 8-bit grey frame the painter already takes, and holds it in the controller's store as that slice's view frame
  unless its exact frame is held (`Controller.holdView`). The painter learns nothing new, and the label, the exact ask and the
  exact frame's place over the view are the controller's own rules, as on our path. The full-range 4:2:0 grey's Y is its sample, so
  the copy is the decoded view (**derived**; the check below compares it with the video on screen).
* **The clock is the video's.** `View.play` and `View.pause` play and pause the video; the cine's period is written into the
  fragments. The slice counter while playing follows the frame callbacks' `mediaTime`, best effort (wrong while playing by up to
  a frame, **measured** headless, `us-element-exact.md` E3: so it labels nothing).
* **The exact frame on request** is today's (`showExact`, the exact downloader, the digest), painted on the canvas, under E1 to E7:
  the claim is made only while paused, on a frame the page seeked to; a play hides the canvas; every pause or seek the page did not
  start (the clip's end, a media key, the context menu) and the page's own load are settled like a press. The seven rules are
  `us-element-exact.md` §3, taken whole; this design adds none and drops none.

### 2.4 What the reader loses, and how the page says so

| | incumbent | element, paused (the canvas up) | element, playing |
| --- | --- | --- | --- |
| window and level, invert | full depth, ours | ours, on the canvas: 8 bits of the converted picture, or the exact frame at full depth | none: the clip as coded |
| the check of what is painted | the view's digest, every frame | the exact frame's digest; the view's picture unchecked | none |
| the label | *AV1 view* / *✓ Lossless* | *AV1 view* / *✓ Lossless* | *AV1 video · not checked* (and *· window at pause* if a window is set) |
| the status line's counts | exact, not exact, no digest | the view's frames counted as *no digest*, its route `element` | the same |

*Built:* the lossless button shows only while paused (the playing label, *AV1 video · not checked*, asks nothing), so E4's press
while playing is not offered; its branch is built (`ElementPlayer.press`) for a later control. A window set while playing is applied at the next pause, on the canvas; the video itself is not filtered (a CSS filter is linear
only and works in sRGB, `us-element.md` §2: not the DICOM window).

## 3. What it adds, what it would remove, what the switch costs

**Adds** (**theory**, counted from the parts above): the fMP4 writer moved in (about 90 lines); the view worker's element module
(the undecoded want, the group buffer, the `MediaSource`, the canvas's draw: about 150); the page's element half (the video, its
events and callbacks, E1 to E7's record of what the canvas holds: about 200, the largest and the one to test hardest); the
painter's `VideoFrame` input (about 30); one metadata field in the ingest. Tests: E1 to E7 each with a mutant, the append order,
the switch off.

**With the switch off nothing changes**: the element's modules are imported only when the switch selects them, the view
worker's `start` branches once, and the incumbent's controller, store, clock and painter run as they do today. The review's
check: the gate and the viewer check byte for byte on the incumbent, the element's modules absent from the page's loaded scripts.

**What it would remove if it won**: at run time, for an ultrasound clip, our view decode, the window's decoded frames (up to
256 MiB) and the copies a frame. **In code, nothing**: DBT keeps the incumbent whole (`docs/lines/codecs.md` 2026-11-10, held for
DBT by Amendment 22), so every part the element bypasses stays. If it won, the ultrasound arm of WebCodecs `prefer-hardware`
painted by us (W, `us-element-exact.md` §5) would not be built.

**The switch's cost**, named: a second picture path on the page with its own state (E1 to E7), the largest single piece of page
logic after the viewer; the fragments' writer to keep true against MSE's rules; a metadata field; and, for the reader, window and
level and the frame check only while paused.

## 4. Open

| question | options | what theory predicts | what decides it | evidence so far |
| --- | --- | --- | --- | --- |
| where the `MediaSource` lives | (a) the view worker, as above; (b) the page | (a) keeps coded frames off the page and the controller whole; (b) reaches engines without MSE in workers | which engines report `canConstructInDedicatedWorker` (Chrome on the phone first) | none read here |
| a failure while playing (`video.error`, an append refused) | (a) the view fails with its reason, the reader reloads without the switch; (b) fall back to the incumbent mid-session | (a) is simplest; (b) needs both paths live at once | how often the phone round sees one | none |
| a check of the paused picture | (a) none, as above; (b) read the paused `VideoFrame`'s planes and compare their grey with the view's digest | (b) only if the engine's frame keeps the decoded planes, unread | the element probe | none |
| the grey form the element plays | 8-bit limited; full with a description; 4:0:0 with `colr`; 10-bit limited (the owner's, open since 2026-12-07) | `us-element.md` §2 | the owner | headless rows only |
| the element on a dialling link | (a) no early dial with the switch, as above; (b) the header as a seventh link field, the switch decided before the dial | (a) needs no link change and loses the dial's head start for the element alone; (b) keeps it at one field more on every AV1 view's link | whether the element wins the race: (b) is worth building only then | none; *added 2026-12-08 by the review* |
| the sequence header in the metadata | M (above); the first frame's (no metadata change, the switch decided late) | M: the init before frame 0, under 8 ms sooner on LTE | the ingest's change reviewed | `fmp4-wt.md` §4, headless, one clip |

## 5. Decided

Nothing: a design for review. What it rests on: the owner's acceptance of the element as a candidate (2026-12-05, 2026-12-07,
Amendment 22), E1 to E7 (`us-element-exact.md`, reviewed), and form M (`fmp4-wt.md` §4, provisional).

## 6. Built (2026-12-08)

`fmp4.js` (the writer, a `colr` box for a full-range stream), `element.js` (the worker's `MediaSource`,
whole groups in decode order, the luma copy), `element-page.js` (the video, the canvas's rules), and a few lines in
`view.js`, `view-worker.js`, `controller.js` and `viewer.js`; the ingest's `--lossy Q G --grey8 420` (from `claude/us-element`) and
the metadata's `sequenceHeader`, the hex of the series' sequence header OBU. `server/dev-server.py`'s policy allows
`media-src blob:`, which the video needs to play a worker's `MediaSource` (Chromium refused it under `default-src 'self'`,
**measured**); the deploy's does not, until the element wins.

*Moved 2026-12-11 (ELEMENT-LAYOUT-BUILD)*: the three modules were `client/decode/fmp4.js` and `client/view/element*.js` at
`0110af423`; they are now [`client/view-element/`](https://github.com/dary-dc/wt-pacs/tree/ee46397bf5da6f14ea82a85fb7b7a90d02a07516/client/view-element), beside `client/view/`, with the element's own glue
(the page's `elementOf`, the view worker's `cover`). The dev image carries them and its policy names `media-src blob:`; prod carries
neither and refuses `?play=element` by name ([`deploy/README.md`](../../deploy/README.md) §Dev and prod images).

**Checked** (headless Chromium, software, a synthetic 160 × 120 ramp of 24 frames at Q 8 G 8, `ee46397bf:lab/element/paths/rules.mjs`, in
the gate): with the switch off no element module is fetched and no video made; the canvas up while paused and down while playing;
the playing label alone while the worker paints meanwhile; every pause, the page's or a script's, settled at a frame's middle; a
script's seek while paused settled on its frame; a slice shown exact drawn again with no seek (E1); the paused canvas within 3
levels of the video under it (a slice off is about 9). The frame map (E3) runs at the rate the fragments are written at, a whole
number of ticks a frame (16 384 a second), read to 0.1 ms: at the clip's nominal rate, or to 1 µs, a 10-a-second clip's frames named
their predecessors (found by the dry run on `ustrus_1`; the check runs at 10 a second since). Mutants: ten killed (two of them the frame map below, one the play below), one survives, the guard that waits for
the page's own seek's callback (a stale callback settles the old frame for a moment; not caught headless). Not checked: PiP and full
screen (E5), a load after a media error (E7's reopen), the D1 wait (no mutant can see it headless).
**The canvas leaves at any play**, the `play` event, the label with it, not on E4's first callback past the play: in one gate run
the video under the opaque canvas presented nothing while playing (**measured**, headless, once in four runs), so the canvas
waited on a callback that waited on the canvas. During play the label claims nothing, so the view shown a moment early is E4's
option A as accepted.

**Protocol C's dry run** (2026-12-08, `ee46397bf:lab/element/paths/`, rows `ee46397bf:lab/element/paths/rows/dry-2026-12-08.jsonl`, read in
`dry-2026-12-08-read.tsv`): one round, each arm twice, mirrored, on `uscine_crc1`–`3`, `ustrus_1` and `usb_cine_long` (`usb_cine_long`
lossy-sourced: timing only). Headless Chromium on a 4-core cloud host, software decoders and SwiftShader, O-hw asking
`no-preference`, P 16.7 ms; the host never saturated a run (every move seen, every fill complete). It shows the harness reads both
arms by one definition; **it claims nothing about a phone**, and its numbers are function checks (**measured**, this host only):
first picture E 91–187 ms, our arms 143–265 ms (from the connect; E's paint is the canvas's copy of the paused video);
on time, loops 2–3: our arms 95–100 % a run, E 83–100 % as M1's bound on the three short clips (callbacks missing headless, as
`us-element-exact.md` E3's cell L found) and 100 % on the two long ones; paused steps: ours a median of one P (16–17 ms), E's
16–50 ms (a seek, a callback, then the canvas's copy and paint). Owed before the phone's cells count: the protocol's mutants.
*Corrected 2026-12-08 by the build's review:* the dry run made E's `MediaSource` at the view worker's start, before the connect, so
its `sourceopen` and init segment fell outside measure 1, where the protocol puts them; it is now made at the connect. Interleaved on
`rules.mjs`'s synthetic ramp (160 × 120, 24 frames), this host, 12 runs a side: E's first picture 123 ms before, 127.5 ms after (medians,
**measured**), inside one P here; the phone's cost is not known. E's back steps at one P are paints of slices the forward steps left
in the store, not seeks: the review's status file.

**The phone's harness** (2026-12-09, `ee46397bf:lab/element/paths/README.md` §The phone): cells P2 and S2 run on the phone's Chrome through
DevTools, a fresh Chrome a run, the series over the Wi-Fi, the device log naming each row's AV1 decoder. Protocol C's two P2 mutants
are planted by the harness, never in the product, and the reader must catch each before the cell counts. **Measured** (headless
Chromium launched and over DevTools, this host, the synthetic ramp, one round a variant): the slow paint cost our loops 2–3 26 points
of frames on time (73.9 % against 97.8–100 % clean), frame 7 dropped was absent from every loop of the element's, and the clean rows
read as neither. A function check of the harness: nothing about a phone. Still owed: S2's mutant, cell T, measures 4 and 5.

## 7. The demo's third arm, `?play=element-seek` (2026-12-09)

Built for showing the owner's team the difference between three arms on one clip (`ee46397bf:lab/element/paths/README.md` §The demo),
not as a candidate of its own: it is `us-element-exact.md` §4's option **D**, "play by seeks", built on the element path. The video
never plays. `View.play` starts a clock on the page's rendering steps (`ElementPlayer`'s `seeks`): at each step the frame due by
the clip's rate is sought, unless a seek is still in flight (that frame is then not shown, and the clock does not wait); the
canvas leaves at the first frame the video presents and the label claims nothing, as under `?play=element`'s play. A slice shown
exact is never sought (E1): the clock draws it on the canvas, which rises over the video until the next frame lands. A pause, a
step or the lossless press stops the clock on the slice the video holds and settles it as a pause (E4). Paused, it is
`?play=element`. What D costs is the seek a frame: the engine decodes from the group's key frame each time (§5.3 there).

**Checked** (headless Chromium, software, `rules.mjs`'s ramp): named first on the status line; while the clock plays the video
stays paused, a frame is sought each period, the canvas is down with the video's label; stopped, the canvas is up at a frame's
middle; a whole loop seeks no slice shown exact and never plays the video; a step while playing stops the clock. Mutants: four
killed (the video played, an exact slice sought, the canvas left up, the play button not told); one survives, a seek issued over
one in flight (headless seeks land within a period, so nothing shows it). The three-arm dry run: §The demo of the harness's page.

## 8. The clip by URL, `?play=element-url` (2026-12-12)

The third element arm (US-MP4-H3-BUILD): the video plays the series' MP4 from its URL, fetched by the browser itself over
HTTP/3, in place of the view worker's `MediaSource`. Dev images only, as the element view is (`deploy/README.md` §Dev and prod
images). What it is compared on is US-ELEMENT-BENCH's.

**The file is progressive, its moov first** (**theory**, chosen over fragmented). A progressive file gives the player every
sample's time, size, place and key-frame mark before any media: `stts`, `stsz`, `stco` and `stss`, read at `loadedmetadata`, so a
seek is one range request to a known offset and the duration is known at once. A fragmented file carries "a number of fragments,
where packets and metadata about these packets are stored together", and "is less compatible with other applications" (**source**,
FFmpeg's formats documentation, the mov muxer); without an index (`sidx`, `mfra`) a player learns where a frame is only by reading
the fragments before it. Bytes (**derived**): a fragment costs 108 B a frame of boxes (`moof` 100, `mdat` 8), the progressive
tables about 4 B a frame plus 4 a key frame; on usb_cine's 64-frame clip (472 941 B as fragmented, H3-ASK-FILL-RUN) about 6.6 kB
against 0.4 kB. "Run a second pass moving the index (moov atom) to the beginning of the file" (**source**, the same, `faststart`)
is the layout written here directly, since every sample size is known before writing.

**Its frames are the transport file's** (`ee46397bf:ingest/coded-frames/mp4.mjs`): each sample is the bundle's AV1 frame without its
temporal delimiters (AV1-ISOBMFF §2.4, as `fmp4.js`'s fragments), one chunk, every G-th frame a sync sample, timed at the page's
`cineFps` so `frameAt` names the same frame as under `?play=element`. The bundle is read, not rewritten, so the exact path and the
view's WebTransport path are untouched. `scripts/demo-series.sh` writes `ID.mp4` beside every optimal-quality view the element
plays (8-bit 4:2:0; exit 3 otherwise, `element.js` `unfit`), `scripts/series-root.sh` serves it as `<id>/clip.mp4`. The writer is
`fmp4.js`'s, sharing its `moov` with the init segment (byte-equal to before, **measured**).

**Served by the web image's nginx** (`ee46397bf:deploy/nginx/element.conf`, only where the image carries `ee46397bf:client/view-element/`):
`/series/clip.mp4` (one series) and `/series/<id>/clip.mp4` (several), the page finding it beside its metadata; byte ranges are
nginx's static serving; `no-cache` as the metadata, so a re-ingested clip is not read stale; `media-src 'self' blob:` (the
policy's `media-src blob:` alone refused the page's own origin). With TLS, HTTP/3 on UDP 443 beside TCP 443 and an `Alt-Svc`
naming it, as nginx's own example: "for better compatibility it's recommended to use the same port for http/3 and https"
(**source**, `ngx_http_v3_module`). It assumes 443 is published as 443 (`compose.yml` publishes UDP too): `Alt-Svc` names a port.

**The aborted range** (H3-ASK-FILL-RUN m4: nginx logged 5.9 MB sent past the page's read on an aborted range, with
`http3_stream_buffer_size 4m`). `http3_stream_buffer_size`: "Sets the size of the buffer used for reading and writing of the QUIC
streams", default 64k (**source**, `ngx_http_v3_module`). Set here to 1m: what nginx can queue past an abort is about the buffer
plus what is in flight (**theory**, H3-ASK-FILL-RUN's reading), and a whole clip is smaller still (0.47 MB for usb_cine); the
rate one stream can reach is about the buffer a round trip (**derived**, H3-ARMS-DESIGN's reading of the 64k cap): 1 MiB is
28 Mbit/s at 300 ms, 56 at 150 ms. Not measured on a path; the bench times it.

**The view worker under it** asks its downloader for nothing (`element.js` `byUrl`): it still dials, for the painter's start and
the slice painted on a pause; the exact frame keeps its own downloader. The page's progress is the video's buffered range from 0.

**Checked** (`ee46397bf:lab/element/paths/url.mjs`; headless Chromium 158, software decode, `rules.mjs`'s synthetic 160 × 120 ramp of 24
frames at Q 8 G 8; nginx 1.29-alpine at the image's digest, the product's template and entrypoint, on loopback): the MP4's 24
samples equal the bundle's frames bit for bit; the exact series gets no MP4 (exit 3); a range answers 206 with its bytes; the
clip is fetched over HTTP/3 (nginx's log, with `--origin-to-force-quic-on`; that `Alt-Svc` alone moves a first visit to HTTP/3
is not checked); the video loads it under the policy, 24 frames long and buffered whole; frames 0, 5, 17, 23, 8 sought each show
their own picture (the ramp frame nearest the paused video's luma). Eight mutants killed: the frames reversed, the clip's
rate off by one, no QUIC listener, the alias on the bundle, the `src` never set, the progress halved or not told at
`canplaythrough`, the policy without `'self'`; the writer's own five in `fmp4.test.mjs` (stss, stco, stts, the durations,
delimiters kept).
Not checked: a phone, a lossy path, a clip larger than its first range, an abort's waste, Firefox and Safari.
