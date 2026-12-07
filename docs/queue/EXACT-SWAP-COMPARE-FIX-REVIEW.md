state: done
started: 2026-12-07 04:06 UTC
heartbeat: 2026-12-07 04:08 UTC
by: eXGzTR9w
outputs: this file (findings); docs/lines/codecs.md's line on claude/us-element (10b8dd315). Read: claude/us-element 2342baded (the fix's 2b08fafe1 and 2342baded; the other commits since 9d88c0083 are RANGE-10BIT-COSTS'), the code at d6244315a, claude/hardware-table's hardware.md, element-step.md §3 at 2342baded. No merge, no PR, no product change.
## Resume
Done 2026-12-07 04:08 UTC. Nothing to resume. Next: CANDIDATES-STATE's need on this row is met (done, no blocker open).
## Findings
Scope: `git diff 9d88c0083 2342baded -- docs/design/` restricted to the fix's two commits (2b08fafe1: us-element-exact.md §5.3-§5.5 and the plain words, us-element.md §1's line; 2342baded: docs/lines/codecs.md). Nothing else touched by the fix: the other lines of that diff (element-colour-match.md, lab/element/, us-element.md's colour row) are RANGE-10BIT-COSTS' commits 01694162b-ea6454121.

**B1 closed.** Each claim checked at its source, d6244315a:
* av1-webcodecs.js: `probe` (line 24) runs `stream("probe").picture`, i.e. `decoder()`'s `configure`, line 85 `hardwareAcceleration: "prefer-software"`: the same configure (source, the code).
* av1-probe.js: every layout's unit is 16 x 16 (`g8` ... `g8f`, width 16, height 16).
* hardware.md §19.1 (claude/hardware-table): "`isConfigSupported` false; `OperationError`" at 16 x 16 `prefer-hardware`; "the device's codec list declares it 96 x 96 to 8192 x 8192 ... The 16 x 16 refusal is that minimum"; `g8f` at 256 x 256 hardware: "`RGBA`, R = G = B = the luma, 65 536 of 65 536 exact"; `no-preference` and `prefer-software`: "`I420`, exact" (software). Quoted as the fix states them.
* hardware.md §4.1: "A decode error closes a WebCodecs decoder with `EncodingError`. There is no fall-back to software inside it"; §12: "`prefer-hardware` on Android is MediaCodec or nothing"; §7: "9.76 % of smartphone device usage had AV1 hardware decode in 2024 Q2". Verbatim.
* av1.js line 40: a failed probe returns a refusal; lines 67-70: the frame goes to av1-dav1d. Derived chain right.
* av1-webcodecs.js line 162 `FORMATS` has RGBX and BGRX, no RGBA, no NV12; line 169 throws `format ${frame.format}`; line 214's R = G = B check in `grey()` exists. The fix's added finding (RGBA refused) holds.
* NV12 platforms: hardware.md's table rows Chrome Windows, Chrome Mac, Safari Mac/iPhone, "8-bit `NV12`" (source). Right.
**B2 closed.** element-step.md §3.1 at 2342baded: "read ahead: those after it"; Chromium read ahead "5 (5-5)" every G; §3.2: "serial decodes assumed (an upper bound where a decoder pipelines)", S23 5.5-8.3 ms at 256 x 256. So 1 decode 5.5-8.3 ms (derived) against 6 serial 33-50 ms; §5.3, §5.5 and the plain words now say undecided until protocol B's cell S, each *Was* kept. "13 on average" = 13.38 (Chromium, G 16 forward). Right.
**m1 closed.** ingest.py `plan(s, representation, split=None, grey8="400")`, its docstring "420 (grey with mid-grey chroma, full range)"; `lossy(..., grey8)` takes it since 087709f04 (an ancestor of d6244315a); us-element.md §1 corrected with its *Was*.
**m2 closed.** client/README.md §Groups at d6244315a: "a jump mid-group decodes from the group's keyframe on one decoder, and the whole group lands in the store"; §5.3's table row now says so, *Was* kept.
No stale "one word", "up to 13", "would not hold" or "lossless only" left outside a *Was* (grep of the page, us-element.md and codecs.md).

Minor and nits (no fix row; for the page's next touch):
* **m1 (minor)**: the review asked §5.4's phones paragraph corrected; only its iPhone sentence was. "Android Chrome: W, by `prefer-hardware`, which on Android is the device's MediaCodec or nothing" still reads as reaching hardware with no condition; on the S23 W reaches it only with the RGBA read and a probe unit of 96 x 96 or more, as "The code" paragraph just above says. A clause pointing there would close it.
* **n1**: the plain words' "at most 21" is derived (16 up to the target at G 16 plus the measured 5 read ahead), not a measured maximum; fine in plain words, unlabelled.
* **n2**: W's RGBA read has a second form: hardware.md §19.1 says "`copyTo` of a hardware frame gives `RGBA`, `RGBX`, `BGRA` and `BGRX` alike", so `readFrame` could map RGBA by asking `copyTo` for RGBX; either is a few lines, the fix's theory stands.
* **n3 (outside this row)**: element-step.md §3.2's "Chromium's read-ahead costs five decodes a step even at G 1" carries the same upper-bound reading B2 corrected here; left to that page's owner.

Fixtures and limits: a reading review; nothing run. Every number is its source's: one Galaxy S23, Chrome 157, 16 x 16 and 256 x 256 units; headless Chromium 158 and Firefox 155, software, one synthetic 552 x 420 clip; one vendor's 2024 Q2 coverage sample. No desktop GPU, no Apple device.
## Result
No blocker; EXACT-SWAP-COMPARE's fix loop ends here.
1. B1: W's code is stated as it must be (hardware first, today's software kept, a probe unit the chip takes, the RGBA read, NV12 read or out), every claim right at d6244315a and hardware.md.
2. B2: D's phone step is now between one and six decodes' time, undecided until protocol B's cell S; the A-over-D sentence provisional.
3. m1, m2 right at ingest.py and client/README.md.
4. One minor left (the Android sentence of §5.4's phones paragraph lacks W's conditions) and three nits, none moving the recommendation.
For the owner: the corrected page now says plainly what painting the phone chip's frames ourselves (W) would really take: ask for the chip first and keep today's software decoder as the fallback, use a start-up test frame large enough for the chip, and read the picture layout the chip returns. I checked each of those against the code and the phone's recorded answers, and they hold. It also no longer calls driving the browser's player frame by frame (D) too slow: only one of the six frames counted is the one you see, so the phone's step test decides. The recommendation is unchanged, W first, the browser's player (A) if the phone shows W inexact, late or costlier; nothing to decide until the phone round runs.
