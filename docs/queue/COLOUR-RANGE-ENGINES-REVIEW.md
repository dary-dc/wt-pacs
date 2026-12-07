state: done
started: 2026-12-07 00:22 UTC
heartbeat: 2026-12-07 00:26 UTC
by: a1J7FiGb
outputs: findings in this file; nothing changed on claude/us-element, nothing merged
## Resume
Done 2026-12-07 00:26 UTC. Nothing to resume. No blocker: no fix rows appended. The two majors, one minor and three nits below are for whoever
next touches element-colour-match.md §5 (or for the phone cells of §5.5 to settle).
## Result
Reviewed `git diff 34b2aefe1 d6244315a` on claude/us-element (COLOUR-RANGE-ENGINES, by VvAkzspJ), a session that wrote none of
it: `docs/video-containers/evidence/element-colour-match.md` §5, `lab/element/range.{py,html,mjs}`, the rows
`lab/element/rows/element-range-2026-12-06/`, one line each of `docs/design/us-element.md`, `docs/lines/codecs.md` and
`lab/element/README.md`. **No blocker.**

**Checked and holding.** (1) The rows: 84 a browser, 14 forms by 3 paths, round 1 equal to round 0 in every pair (re-read
from the jsonl); every cell of §5.2's first table matches them, the medians "right" and "limited" as stated, `fullRange` as
reported (measured, theirs). (2) Re-derived from the fixture, fetched today by `lab/av1/fetch_data.sh uscine_crc1` (SHA-256
pinned): 185 levels used; `16 + s x 219 / 255` rounded half up gives 220 codes, 36 levels one off (4, 11, ..., 251), 7.38 %
of the 4.88 M pixels on them, mean 0.0738, largest 1, 59.45 dB; `64 + s x 876 / 255` gives 256 distinct codes (D). Bytes:
-7.79 %, +3.30 %, +13.20 % against 8-bit full, +12.0 % 10-bit limited against 8-bit limited (D, from forms.json). 2 codes x
2.8 JNDs = 5.6 (D). (3) Sources at the pins, fetched today and found verbatim: Chromium 81fe13f1638a
(dav1d_video_decoder.cc 218-221, davxd_video_decoder_base.cc 456, mp4_stream_parser.cc 849, box_definitions.cc 1109,
video_resource_updater.cc 1145, video_codec_string_parsers.cc 58, media_codec_bridge_impl.cc 604,
media_codec_video_decoder.cc 1335-1336); Firefox bc2fd9432740 (libdav1d.c 151, DAV1DDecoder.cpp 295 and 245,
AOMDecoder.cpp 691-730: the monochrome branch does fall through to `br.ReadBit();  // separate_uv_delta_q`, which the AV1
color_config does not read for mono_chrome, AndroidDecoderModule.cpp 195, StaticPrefList.yaml `value: false`); Bugzilla
2057759 RESOLVED FIXED, status 157 fixed, and 2055639 NEW, titles as quoted; WebKit 8db7d085d1e0 (AV1Utilities.cpp 1142,
CMUtilities.mm 604, LibWebRTCDav1dDecoder.cpp 207-209) (S). Not re-fetched: the two WebKit bug pages and the Firefox
SharedPlanarYCbCrImage patch. (4) `scripts/comment_budget.sh` passes on the three lab files.

**Majors (none blocks; the owner decides nothing from §5 alone).**
* M1: option (d) "no merged levels" is true of the codes, not of the screen. Shown, 10-bit limited's mean error is 0.234
  (Chromium) and 0.288 (Firefox), against 0.210 for 8-bit full read right and 0.292 for 8-bit limited (measured, §5.2's
  second table): each engine's 10-to-8-bit step puts levels one off again (Chromium 224, 235, 255; Firefox 96, 160, 224, 235).
  In Firefox 10-bit limited is shown as far from the stored levels as 8-bit limited (0.288 against 0.292) for 12 % more bytes.
  §5.4 carries the numbers, but §5.6, the plain words, us-element.md's line and codecs.md's line say "merges none" / "keeps
  every 8-bit level" with no such clause, and the +3.3 % is at unequal coding error (0.192 against 0.210), so it is neither
  the price at equal quality nor the price on screen. Each should add: "on screen, one level off at a few levels by each
  engine's 10-to-8-bit step; Firefox gains ~0 over 8-bit limited".
* M2: §5.1's WebKit software path cites LibWebRTCDav1dDecoder.cpp, which reads no range: its frames carry
  `encodedImage.ColorSpace()` only. The range is set in `Source/WebCore/platform/libwebrtc/LibWebRTCVPXVideoDecoder.cpp`:
  "`} else if (RefPtr videoInfo = createVideoInfoFromAV1Stream(data))`" (184), from a sequence header **in the chunk**, since
  `createVideoInfo` returns nullptr for AV1 ("`if (!isVPx) return nullptr;`", 223-224) so the description is not read;
  then "`bool isFullRange = colorSpace && colorSpace->fullRange.value_or(false);`" (325); with no sequence header seen and no
  `config.colorSpace`, `VideoFrameLibWebRTC.cpp` 39-41's default is BT.709 "`.fullRange = false`" (S, at the pin). So
  Safari's software path reads full range only from an in-band sequence header (or config.colorSpace); the Safari cell
  should name whether the chunks carry one.

**Minor.** m1: `range.py`'s CODED has no 10-bit full form without a description, so §5.2's "10-bit full" row covers the
described form only; the undescribed one (Chromium predicted limited by §5.1) is not measured. Say so in the table.

**Nits.** N1: Firefox's 10-bit limited is one dark at 224 and 235 too (223, 234), not "at the middle" only. N2: Chromium's
`fullRange` is false "exactly in the stretched cell" among the full-range codings; the limited codings report false too,
rightly. N3: the dav1d quote spans 218-221 at the pin, not 216-221.

Fixtures and limits: a reading review plus re-derivation; nothing re-run in a browser; the rows are COLOUR-RANGE-ENGINES'
(headless Chromium 158 and Firefox 155, software decode and compositing, one 4-core container, `uscine_crc1` only: one grey
B-mode cine, 552 x 421, 21 frames); no phone, no Safari, no GPU compositor.

For the owner: the question was which browsers show our grey ultrasound view with all its grey levels. The answer checks
out: I re-read every measured row, recomputed the level arithmetic from the clip itself, and found the quoted browser code
word for word at the versions named. TV-style levels (limited range) play right everywhere tested, costing one level of
error on 36 of 256 greys, about the size of the compression's own error; full range plays right in Chrome only when the file
says so, and never in Firefox 155. Two cautions. The new 10-bit option stores every grey distinctly, but the browsers then
round it back to 8 bits on screen and land one level off at a few greys again; in Firefox it ends up as accurate as the
cheaper 8-bit TV levels, so its gain is real in Chrome and about nil in Firefox, for 3 to 12 % more bytes. And Safari's
software decoder learns the range only from a header inside the video data, which the phone test should confirm. No decision
is asked of you.
