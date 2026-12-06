# Who writes the fragmented MP4 that element playback appends: the server or the client?

Element playback (`../../design/us-element.md`) hands the video element a `MediaSource` fed with fragmented MP4. Our frames
arrive on WebTransport as envelopes (`[4B len][4B display_index][coded frame]`, `../../WIRE.md` §The envelope), each coded
frame an AV1 payload (`../../av1/payload-format.md`: a 16-byte header, the frame lengths, one temporal unit). Either the
server writes the fragments and the envelope carries them, or the client writes them from the envelope it already has. This
file answers which, by the bytes a frame, the first picture, and the code each side needs. Headless Chromium on one cloud
container, **software decode only**: nothing here speaks for a phone's hardware decoder.

## 1. Protocol (pre-registered 2026-12-06, before any run, by the queue row that runs it)

**What the standards ask** (**source**, opened 2026-12-06):

* "An ISO BMFF initialization segment is defined in this specification as a single File Type Box (ftyp) followed by a single
  Movie Box (moov)." and "An ISO BMFF media segment is defined in this specification as one optional Segment Type Box (styp)
  followed by a single Movie Fragment Box (moof) followed by one or more Media Data Boxes (mdat)."; the append fails when "At
  least one Track Fragment Box does not contain a Track Fragment Decode Time Box (tfdt)"
  (https://www.w3.org/TR/mse-byte-stream-format-isobmff/).
* AV1 in ISO BMFF: the `av01` sample entry with an `AV1CodecConfigurationRecord` whose fields "SHALL be equal to" the
  sequence header's (`seq_profile`, `seq_level_idx_0`, …); in a sample, "OBUs of type OBU_TEMPORAL_DELIMITER, OBU_PADDING, or
  OBU_REDUNDANT_FRAME_HEADER SHOULD NOT be used" (https://aomediacodec.github.io/av1-isobmff/).

So every field a fragment needs is already in the envelope or the series' metadata (**derived**): the sample's bytes are the
temporal unit less its temporal delimiter; `tfdt` is `display_index × duration`; sync is the key frame; the init segment's
`av1C` and size come from the first key frame's sequence header, which the client already parses (`client/decode/av1-payload.js`
`sequence()`).

**The two forms.**

* **C, the client writes.** The wire is today's: envelopes of AV1 payloads. The page builds the init segment from frame 0's
  sequence header, and each fragment (`moof` + `mdat`, one sample) from its envelope, then appends.
* **S, the server writes.** The envelope carries a ready fragment; the init segment travels the same media stream as one more
  entry, asked first in the same batch of asks (no extra round trip). The server is codec-agnostic (`../../WIRE.md`: "The
  coded frame is the bundle's entry as stored"), so S is served by today's server from a bundle whose entries are the
  fragments: the bytes on the wire are those a server-side writer would send; the time the server would spend writing them is
  not measured (**theory**: microseconds a frame, the same work C does on the page). The fragments of S are written by the same
  muxer as C, so the two forms differ only in where it runs.

**Fixture.** `uscine_crc1` (21 frames, 552 × 421, 8-bit grey, sound, `../../FIXTURES.md`), coded by ffmpeg's libaom-av1 as
`lab/element/clip.py` codes (cpu-used 6, one pass, constant quality 8, no lag, no alt-ref, no denoise, aq-mode 0) at G 8, as 8-bit
4:2:0 with neutral chroma, full range: the form element playback needs (design §2). Not the product's ingest (its lossy writer
has no 4:2:0 yet), so the bytes are an encoder's of the same settings, not the product's series. `usb_cine_long`'s first 64
frames as a function check only. Limits: one clip of 21 frames, one patient; the per-frame overhead is a constant, so its share
falls as frames grow.

**Cells.**

* **B, bytes** (exact, no runs): per frame, the envelope's bytes in each form, and the init segment's.
* **P, the first picture and the whole clip**, the real server (`series-server`, `--stream-mode shared`) through two links:
  **LOOP**, loopback; **LTE**, `lab/scripts/link_impair.py` as `lab/window-v0/jump.mjs` writes it (19 ms one way, 50 Mbit/s,
  a 3 300-packet queue, 0.1 % loss), the relay alone on the fourth core, the browser and the server on the other three. Each
  open: a fresh browser, the probe page from a static host on loopback, then **start** just before `new WebTransport(...)`;
  the asks (S: the init entry, then 0 … 20; C: 0 … 20) as pipelined `request_frame`s; every envelope appended in order to one
  `SourceBuffer` of a muted video that was told to play. **First picture**: start to the video's first
  `requestVideoFrameCallback`. **Whole clip**: start to the last fragment's `updateend`. Also: the bytes read on the media
  stream, and C's muxing time summed over the clip.
* **Order and runs.** 10 rounds a link, each round C S S C, a fresh browser each open: 80 opens. The two opens of one form in a
  round give the A/A spread.

**Predictions (theory).** B: S's envelope carries a `moof` (`mfhd`, `traf` with `tfhd`, `tfdt`, `trun`) and an `mdat` header,
about 100 bytes, in place of the payload's 20-byte header and the 2-byte temporal delimiter: about +80 bytes a frame, and an init
segment under 1 KB once. P: at 50 Mbit/s 1 KB is 0.16 ms, and the muxing is tens of microseconds a frame: a **tie** on both links,
inside the A/A spread. Code: C needs a muxer on the page (about 100 lines) and no wire or server change; S needs the same muxer
on the server, a new form of coded frame on the wire (a wire change is the owner's), and the page still keeps the init segment and
the order of appends.

**Verdict, written before the runs.** Per link, the paired difference per round, mean of C's two opens less mean of S's two,
for the first picture and for the whole clip: its median, range and n; the A/A spread is the median over rounds and forms of
the absolute difference between a form's two opens. A median difference inside the A/A spread is a **tie**. An open that fails
(an append error, no picture in 30 s) is counted apart and named; over 1 in 10 of a form's opens voids the link. If P ties, the
recommendation goes to the form with less code and no wire change; a measured difference outside the spread is reported with its
sign and decides unless the code says otherwise, stated.

## 2. Results, 2026-12-06 (**measured**)

Host: one cloud container, 4 vCPU, 15 GB; the browser (Playwright's Chromium, headless, software AV1 decode), the two servers
(`series-server` at this branch, release build, `--stream-mode shared`, one a form) and the static host on cores 0-2, the relay on
core 3. Fixture `uscine_crc1` as §1 codes it: 21 frames, 513 018 bytes of payloads (24.4 KB a frame). 80 opens, none failed.
Rows: [`lab/element/fmp4/rows/fmp4-wt-2026-12-06/rows.jsonl`](../../../lab/element/fmp4/rows/fmp4-wt-2026-12-06/rows.jsonl).

**B, bytes** (exact). Every fragment is 86 bytes longer than its payload: a 100-byte `moof` and an 8-byte `mdat` header in place of
the payload's 20-byte header and the 2-byte temporal delimiter. The init segment is 629 bytes. On the media stream, envelopes
included: C 513 186 bytes, S 515 629, **+2 443 bytes (+0.48 %)** for the clip; the per-frame share falls as frames grow.

**P, first picture and whole clip** (ms from `new WebTransport`; paired difference C − S per round, median, range, n 10; A/A the
median difference between a form's two opens in a round):

| link | first picture C | first picture S | C − S | A/A | whole clip C | whole clip S | C − S | A/A |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LOOP | 34.1 (18.7-41.7) | 32.3 (16.6-41.5) | +3.0 (−14.3 to +13.0) | 5.7 | 20.9 | 18.9 | +2.5 (−0.5 to +5.6) | 2.8 |
| LTE | 225.5 (203.6-231.8) | 210.2 (193.6-233.3) | **+14.8 (−2.3 to +26.1)** | 5.8 | 356.0 | 355.3 | −0.2 (−2.0 to +4.9) | 1.9 |

C's muxing, the whole clip on the page: median 3.3 ms on LOOP, 3.6 ms on LTE (0.16 ms a frame). The relay flagged 5 of 40 LTE opens
as void by its own clock check (p99 of a packet's lateness over 1 ms, at most 3.4 ms); the protocol named no rule for them, so they
are kept, and the medians move by under 2 ms without them.

**By the protocol's rule**: LOOP ties for the first picture and the whole clip. LTE ties for the whole clip, and **S shows the first
picture 14.8 ms sooner**, outside the A/A spread: a miss of the prediction (tie). The rows say why (**derived**): S's first envelope is
the 629-byte init segment, complete at 120.8 ms, so its `SourceBuffer` is open and initialised while frame 0's 24 KB still crosses the
link; C learns the init only from frame 0, complete at 212.5 ms, and only then creates the `SourceBuffer` and appends the init and
the frame in a row. So the gain is the init segment arriving **before** the first frame, not the server writing the fragments; a
client that has the sequence header before frame 0 (from the series' metadata, 13 bytes here) should get it with today's wire.
That is a new claim, tested in §3 under its own protocol.

## 3. Added after §2, before its own runs: the init segment from the metadata (pre-registered 2026-12-06)

**Form M**: today's wire, as C, but the page holds the key frame's sequence header OBU before the session (what the series'
metadata would carry; here passed in the page's query), and at **start** builds the init segment from it, opens the `SourceBuffer`
and appends the init while the session dials; each frame is then muxed and appended as C's.

**Cell and order**: cell P of §1 on LOOP and LTE, 10 rounds a link of M S S M, a fresh browser each open; the rules of §1's verdict.
**Prediction (theory)**: M ties S on both links for the first picture (the init is appended before frame 0 arrives in both), and
ties both C and S for the whole clip. If M ties S, the init's timing, not who writes the fragments, made §2's LTE difference.

### 3.1 Results, 2026-12-06 (**measured**)

The host, fixture and rules of §2; 80 opens, none failed; the relay voided 3 of 40 LTE opens by its own check, kept.
Rows: [`rows-m.jsonl`](../../../lab/element/fmp4/rows/fmp4-wt-2026-12-06/rows-m.jsonl).

| link | first picture M | first picture S | M − S | A/A | whole clip M | whole clip S | M − S | A/A |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LOOP | 23.4 (18.6-34.9) | 26.2 (14.9-39.6) | −3.4 (−8.6 to +5.2) | 5.2 | 22.1 | 19.5 | +2.5 (−2.1 to +9.7) | 2.8 |
| LTE | 213.7 (201.3-231.7) | 206.4 (193.7-237.4) | **+7.6 (−12.8 to +15.8)** | 4.4 | 357.5 | 354.9 | +2.0 (−15.9 to +6.2) | 3.1 |

**By the rule**: LOOP ties; on LTE the whole clip ties and S's first picture is still sooner, by 7.6 ms, outside the A/A spread of
4.4 ms: the prediction (a tie) missed again, by half of §2's 14.8 ms (the two campaigns were not interleaved with each other, so that
halving is **derived**, not measured).

**A diagnostic, not pre-registered** (40 more LTE opens, M S S M, the page also recording when frame 0's envelope completed and when
its append ended; [`rows-m-frame0.jsonl`](../../../lab/element/fmp4/rows/fmp4-wt-2026-12-06/rows-m-frame0.jsonl)): M − S, median of
10 rounds, frame 0 complete **+5.2 ms** (−0.8 to +10.0), frame 0 appended +6.1 ms, first picture +6.8 ms, the video's
`expectedDisplayTime` +5.8 ms. So what is left of the difference was already there when frame 0's last byte reached the page, before
any muxing; the page's own work on frame 0 (parse, fragment, append) took about 1 ms more in M than appending S's ready fragment. Why
frame 0 completes later in M is not shown (**theory**: M's init append at start competes with the session's dial for the page's main
thread or the three shared cores). And the first-picture clock is coarse: `requestVideoFrameCallback`'s time is the rendering step's,
which in some opens reads before the append's own `updateend` (median −1.7 ms in M, −2.5 ms in S), so differences under one display
period (16.7 ms at 60 Hz) are within the clock's grain, as protocol B of the design says of its own cell.

## 4. Verdict and scope

* **Bytes** (exact): the server writing fragments adds 86 bytes a frame and a 629-byte init segment, +0.48 % on this clip.
* **First picture** (measured, headless Chromium, software decode, one 21-frame clip): a tie on loopback; on the LTE form the
  server's fragments came first by 14.8 ms against today's client (init built from frame 0), and by 7.6 ms against the client that
  takes the init from the metadata, both under one 60 Hz display period. Most of the first gap is the init segment arriving
  before frame 0; the rest sits in frame 0's arrival, not in the client's muxing. **Whole clip**: a tie everywhere.
* **Code** (counted, and **theory** for the server): the client's writer is `lab/element/fmp4/fmp4.js`, 92 lines with 83 of
  code, using the client's existing sequence-header parser; its muxing costs 0.16 ms a frame on this host. The server's form needs
  the same writer in Rust plus either a second stored form of the ultrasound view (as this probe packed it) or fragmenting in the
  send path, and changes what an envelope carries for one series kind, which is a wire change (the owner's). The client keeps
  needing the payload anyway for the exact frame and the WebCodecs neighbour, so S would add a second form beside it, not replace it.
* **Recommendation (provisional)**: the client writes the fragments from the envelope (form M: the series' metadata carries the
  13-byte sequence header, so the init segment is appended before the first frame). It keeps the wire, the bundle and the server
  as they are, for a first-picture cost of under 8 ms on the LTE form that this clock cannot resolve below one display period.
  What would overturn it: a phone where the gap grows (hardware decode, a slower main thread), measured by protocol B's cell F.
* **Not covered**: a phone, hardware decode, Firefox and Safari (`ManagedMediaSource`), frames over one group of 21, other links,
  the server-side writer's own time, the function check on `usb_cine_long` (its source, zenodo, answered HTTP 504 twice on
  2026-12-06; not run), and the product's own lossy ingest (no 4:2:0 lossy form yet).
