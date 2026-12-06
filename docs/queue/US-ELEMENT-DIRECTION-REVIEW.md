state: started
started: 2026-12-06 07:26 UTC
heartbeat: 2026-12-06 07:30 UTC
by: tXgJCJAy
outputs: findings in this file (no branch, nothing merged); reviewed claude/us-element at 9b910f552 and docs/lines/codecs.md here at 4945f2189
## Resume
Findings written (2026-12-06 07:29 UTC). Next: append US-ELEMENT-DIRECTION-FIX and its -FIX-REVIEW to docs/queue-2026-11-30.md (rows after this
row, briefs at the end), add the fix review to the needs of HW-CLIP-KIT, HW-WEBCODECS-CLIP and ELEMENT-CLIP-PHONE; set done.

## Findings

Read blind from the status file and the brief: `git diff main...9b910f552` (the glossary, `docs/lines/codecs.md`'s In flight,
`docs/design/us-element.md`), and `git show 4945f2189` (the two decisions here). Every quote of §3 fetched 2026-12-06 07:40 UTC and
matched verbatim (17 of 17; the PS3.6 UID matched once its zero-width spaces were dropped). Every internal claim opened at its file:
`hardware-decode.md` §1 and §4, `guide.md` line 247 (483 levels as 187), `claude/hardware-table:docs/decode/hardware.md` §19
(`c2.qti.av1.decoder`, 65 536 of 65 536, 36.09-45.51 ms, 4:0:0 failing at flush), `FIXTURES.md` (`uscine_crc1`-`3`: 21, 25, 28 x
552 x 421, 32 a second, sound), `ingest/coded-frames/ingest.py` (`lossy` ignores `grey8`; the 4:2:0 form is full range, neutral
chroma), `claude/phone-tour:lab/devices/hwdecode.js`, `claude/view-feel:docs/phone-rows/view-feel.md` §5. All hold.

**Blockers** (each in a pre-registered protocol, so each must be fixed before HW-CLIP-KIT builds and before either phone run):

* **B1, protocol A §5, *late* is undefined.** "a paced run: the clip three times at 32 a second from a timer; a frame whose output
  comes after its due time is **late**" does not say when each `decode()` is called against its due time. Fed at its due time, every
  frame is late (a decode takes 5.50-8.26 ms warm, **measured** §19); fed all at once, nothing is paced. Nor does it say whether the
  paced run is per arm and round, or whether "at most 1 % late" is per run or pooled: one run is 63-84 frames (21-28 x 3,
  **derived**), so 1 % of a run is under one frame. Fix: the feed time (for example frame i fed at t0 + i/32 and due at t0 + (i + k)/32,
  k stated), the paced run per arm per round, and the 1 % pooled over a form's hardware rounds, with its n.
* **B2, protocol A §5, V's exactness cannot tell a decoder from a conversion.** V's frames are judged by "the R plane" of the
  hardware `RGBA` against "the luma of the same frame decoded by the round's software arm". R = Y only while chroma is neutral, and
  §2 names the risk that a lossy 4:2:0 stream leaves neutral. So a bit-exact decode with non-neutral chroma reads *Not exact*, the
  verdict meant for the decoder. **Source**, the AV1 specification §7.2 (https://aomediacodec.github.io/av1-spec/): "When
  film_grain_params_present is equal to 0, decoders shall produce output frames that are identical in all respects and have the same
  output order as those produced by the decoding process specified herein." So a hardware decoder's samples should equal dav1d's,
  and the open question is only the conversion. Fix: read the software arm's `I420` U and V planes (they come back, §19) and record
  per frame whether they are all 128; judge V's R against Y only on frames whose chroma is neutral, and report the rest as a third
  outcome (*chroma not neutral*, with the count and the largest offset), not as *Not exact*. That check runs headless in the dry
  run, so risk 2 is known before the phone.
* **B3, protocol B §6 cell F, the two arms end at different events.** The element ends at "`requestVideoFrameCallback`", WebCodecs
  at "the paint's callback", but protocol A's probe has no paint (it decodes and reads back), and the two callbacks are not the same
  moment: rVFC reports the compositor's `presentationTime` and `expectedDisplayTime`, a canvas has neither. The start, "the first
  byte handed over", is also open for the element (the `MediaSource`'s creation and `sourceopen` are part of its cost). Fix: one
  start for both (the page's handing of the first byte, `MediaSource` creation included), one end event defined for both (for
  example the first `requestAnimationFrame` after the frame is drawn or attached, with rVFC's `expectedDisplayTime` kept beside it
  for the element), the WebCodecs arm's paint named as a part of the element probe, and the bias of the choice stated.
* **B4, protocol B §6 cell P, its verdict counts the wrong thing and its runs are not given.** "no dropped frame and no
  `presentedFrames` gap in at least 9 of 10 rounds": cell P is "three loops at rate 1", with no rounds given (the 10 rounds are cell
  F's); and §3 quotes the rVFC draft itself, "we might not get a callback for every frame (as measured by a discontinuity in the
  presentedFrames)", so a gap is a missed callback, not a dropped frame. Fix: P's runs (for example 10 opens, three loops each,
  reloaded), the verdict on `droppedVideoFrames` (normative, quoted in §3) alone, the gaps recorded as a description, and
  `totalVideoFrames` checked against the frames played so a stall cannot pass as zero drops.

**Minor** (the fix row may take them; none blocks):

* **m1** `docs/glossary.md`: *element* is DICOM's word (Data Element, PS3.5 §7.1), and the lab's code uses `element` for a tag's
  element number (`lab/metadata-store/repetition/measure.py` line 61). The entry rules out *native* but not this; `us-element.md`
  says "the element" bare throughout. Say "not DICOM's Data Element" in the entry, and "the video element" where the page is bare.
* **m2** §3: "its video syntaxes end at ... .108" holds for compressed video only: PS3.6 2026e also lists "1.2.840.10008.1.2.7.1
  SMPTE ST 2110-20 Uncompressed Progressive Active Video" (to .7.3). And the status file's "HTJ2K `.4.201`-`.204`": .204 and .205 are
  "JPIP HTJ2K Referenced" and "JPIP HTJ2K Referenced Deflate", not still images. Neither changes the conclusion (no AV1).
* **m3** `docs/lines/codecs.md` here, the 2026-11-10 decision: the correction is inserted mid-bullet, before "D <= 10 at its own
  depth, ...", so the rest of the 11-10 decision reads as part of the correction. Move the correction to the bullet's end.
* **m4** §5 Commands: `--lossy 8 8` must go with `--exact-series ID` (`ingest_coded.py` refuses it alone, its lines 40-41); name it.
* **m5** §5 the device log: a round holds both arms (ABBA), so "names a hardware decoder ... and no software one" needs the log lines
  attributed to an arm, by the arm's wall-clock start and end against logcat's timestamps; dav1d in the renderer logs nothing, while a
  fallback to `c2.android.av1.decoder` would. State which names count as software.
* **m6** §6: the fragments must carry the clip's 32 a second as sample durations; the ingest's y4m header says `F25:1` (no matter
  for single frames, but the element's clock reads the container). A note for FMP4-WT and ELEMENT-STEP.
* **m7** §5 and §6 give the owed tools' entries, not yet a run from a fresh checkout (build, forms, serve, `adb reverse`, pull the
  rows); complete once HW-CLIP-KIT and the element probe land, so the brief's "commands complete for a local run" is met only then.

**Held**: the term and its definition; DBT untouched in both decisions, each dated with Amendment 22's substance; theory, measured
and source labelled on every line read; both risks named (§2); fixtures and their limits stated (one phone, `usb_cine_long` lossy-sourced,
function only); verdict rules written before any run; `?mutate` required. `scripts/check_links.py` not rerun (docs-only, links read).
