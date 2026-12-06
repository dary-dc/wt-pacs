state: done
started: 2026-12-06 08:41 UTC
heartbeat: 2026-12-06 08:44 UTC
by: Kywwci9m
outputs: findings in this file (no branch, nothing merged); reviewed claude/us-element at 78ba55ed7 against 9b910f552, and docs/lines/codecs.md here at 70ad5e239; docs/lines/codecs.md In flight updated here
## Resume
Done 2026-12-06 08:44 UTC. Nothing left to resume. No blocker open: HW-CLIP-KIT is free to start, then HW-WEBCODECS-CLIP and ELEMENT-CLIP-PHONE
once their other needs are met. n1-n3 below are for HW-CLIP-KIT's author or a later amendment, before any phone run; none blocks.

## Result

1. **B1-B4 closed** in §5 and §6 as written, each checked against the brief's worked case (below). **m1-m7 closed or answered.**
2. **Nothing changed beyond the four and the minors**: `git diff 9b910f552 78ba55ed7` touches `us-element.md` (§2's wording,
   §3's PS3.6 line and the AV1 §7.2 quote, §4's wording, §5, §6), `glossary.md` (one clause) and `codecs.md`'s In flight; no cell,
   fixture or verdict moved but by B1-B4, m4, m5 and m6. Each amendment is dated at its section's head, the pre-registration kept.
3. **Three minor notes** (n1-n3), none a blocker: a constant output delay would read as *late*; P's wall-time start; F's start
   sentence reads backwards.
4. **Fixtures and limits**: a review of text; nothing built or run. `scripts/check_links.py` 0 unresolved and
   `check_personal_paths.sh` clean on `78ba55ed7`; no gate (docs only). Sources re-fetched 08:42-08:43 UTC: PS3.6 Annex A and
   the AV1 specification.

**For the owner, in plain words.** The four rules the first review asked for are now written so that two people running the phone
tests would count the same things: a frame is late only if it comes out more than two frame-times after it was handed over; the
lossy check compares only frames whose colour parts the software decoder shows to be exactly neutral, and counts the rest apart;
"first picture" starts and ends at the same moments for both ways of playing, with its timing bias written down; and dropped
frames are counted with the browser's own counter, with a time limit so a frozen video fails. I tried each rule on the example the
queue gave and each came out as intended. Nothing else in the protocols moved. Three small wording points are left for whoever
builds the tools; none needs fixing before that work starts. The tools (HW-CLIP-KIT) are next; the phone runs follow them.

## Findings

Read blind (I wrote neither the direction nor its fix), from the brief, `docs/queue/US-ELEMENT-DIRECTION-REVIEW.md`, and
`git diff 9b910f552 origin/claude/us-element` (`78ba55ed7`); the ledger's `codecs.md` at `70ad5e239`.

**The worked cases** (each **derived** from the text as written, no run):

* **B1, a warm decode of 6 ms fed at its due time.** §5 *The paced run*: frame *i* fed at t0 + *i*/32 s, due at t0 + (*i* + 2)/32 s.
  Fed on time, its output is at feed + 6 ms, 56.5 ms before due: not late. Fed at its *due* time instead, its feed fires two
  periods late, more than one, so it is counted late and reported apart as *fed late*: the timer's fault cannot pass as the
  decoder's. The paced run is per run (two hardware runs a round), its first frame left out; n = 8 x 2 x (21 x 3 - 1 + 25 x 3 - 1
  + 28 x 3 - 1) = 8 x 2 x 219 = 3 504, 1 % = 35.04, so at most 35: as written. **Closed.**
* **B2, a V frame bit-exact with chroma at 129.** The software arm's U or V is not all 128, so the frame is *chroma not neutral*,
  its largest offset 1, not judged; it cannot read *Not exact*. A hardware frame wrong where the software chroma is 128 is still
  judged, and caught. *Unresolved* when no frame is judged; the dry run counts them (`hwclip.sh dry` entry). The AV1 §7.2 quote
  matches the specification verbatim (re-fetched 08:43 UTC, under "General decoding process"), as the review gave it; film grain
  off follows from `ingest.py`'s `lossy_args` passing `--denoise-noise-level=0` (read at its line 265), labelled **derived**.
  **Closed.**
* **B3, one start and one end.** Both arms start before their decoder exists (MediaSource, `sourceopen` and init segment in E;
  `VideoDecoder` and `configure()` in W), both in the element probe's page; W's paint named (`drawImage` on a 2D canvas); both
  end at the first `requestAnimationFrame` after the frame is attached or drawn, rVFC's times kept beside; the bias stated as
  **theory** (up to one display period each, E's callback best effort) and a difference inside a period reported as such.
  **Closed** (n3 on the wording).
* **B4, an rVFC that misses one callback with no dropped frame.** `droppedVideoFrames` 0, `totalVideoFrames` >= 63, the loops
  inside 63/32 s + 0.25 s = 2.22 s: the open passes, the gap described, not judged. **A stall of 2 s with no drop**: the loops take
  about 1.97 + 2 = 3.97 s > 2.22 s, so a *stall*, counted apart, not *without dropped frames*. P's runs given (10 opens a form,
  reloaded, three loops); the counters' carry across loops marked **theory**, checked in the dry run. **Closed** (n2 on the clock).

**The minors.** m1: the glossary says "nor DICOM's Data Element (PS3.5 §7.1)"; the page has no bare "the element" left (two hits
read: "the element path", "the element probe's page", both qualified). m2: PS3.6 Annex A re-fetched 08:42 UTC: ".7.1 SMPTE ST
2110-20 Uncompressed Progressive Active Video", ".7.2 SMPTE ST 2110-20 Uncompressed Interlaced Active Video", ".7.3 SMPTE ST
2110-30 PCM Digital Audio", ".4.204 JPIP HTJ2K Referenced", ".4.205 JPIP HTJ2K Referenced Deflate"; no "AV1" anywhere in the
annex: the fix's text holds. m3: the correction now ends the 11-10 bullet, "its first sentence only" (`70ad5e239`). m4:
`ingest_coded.py` lines 40-41 refuse `--lossy` without `--exact-series`; the command names both. m5: logcat `-v epoch`, one
clock, software names listed, a run naming none is *not hardware*. m6: sample durations 1/32 s in the fragments. m7 answered
(the fresh-checkout sequence owed with the tools, said in both Commands).

**Minor notes, new** (none blocks; for HW-CLIP-KIT or an amendment before the phone):

* **n1, §5: a constant output delay reads as *late*.** A decoder that keeps up with 32 a second but holds its output k >= 2
  periods (a pipeline of input buffers) makes every frame late and the form *Exact but slow*, though it plays at the clip's rate
  (**theory**). §19's 5.50-8.26 ms are four single decodes a unit at 256 x 256 (`claude/hardware-table:docs/decode/hardware.md`
  §19), not a continuous feed, so this phone's delay under a stream is **not measured**. The per-frame decode-to-output time is
  recorded, so the rows will show it; worth a line under *Verdict* saying how a steady lag is told from a growing one (for
  example, late frames reported with whether the lag grows over the run), written before the run.
* **n2, §6 cell P: the wall time's start is not named.** "the three loops' wall time" against 63/32 s + 0.25 s: from `play()`, the
  element's start-up (hardware start-up was 36-46 ms at 256 x 256, **measured** §19) falls inside the 0.25 s; from the first
  presented frame it does not. Name the start (for example the first rVFC after `play()`).
* **n3, §6 cell F: the start sentence reads backwards.** "just before the page hands over its first byte, the MediaSource's
  creation ... inside E's time": creation comes before any byte is handed over, so the clock starts before the `MediaSource` (E)
  or the `VideoDecoder` (W) is constructed. The clause after the comma makes the intent clear; the sentence could say it first.

**Held beyond the four**: theory, derived, measured and source labelled on every line changed; fixtures and their limits
unchanged (`uscine_crc1`-`3`, sound, 552 x 421, 21/25/28 frames; `usb_cine_long` a function check; one phone; no sound breast
cine); both amendments dated "before any run".
