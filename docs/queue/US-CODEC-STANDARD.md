state: done
started: 2026-12-06 09:16 UTC
heartbeat: 2026-12-06 09:27 UTC
by: wbWDp3oL
outputs: claude/us-element 451a0a572 (protocol 4384532f7, rows eaf22fad8): docs/video-containers/evidence/hevc-and-h264-beside-av1.md; lab/element/codecs/ (bytes.py, compare.py, rows/); one line each in docs/design/us-element.md §3 and docs/lines/codecs.md; no PR, not merged
## Resume

Done 2026-12-06 09:27 UTC. Nothing to resume.

## Result

* **Bytes (measured)**, `uscine_crc1`-`3` (sound, grey liver, 552 x 421, 74 frames, one scanner; no sound breast clip exists
  here), 8-bit 4:2:0 neutral chroma, G 8, low delay, fixed quantizer; aomenc 3.15.1 (the ingest's lossy settings), libx265 3.5,
  libx264, each at two efforts: at the PSNR AV1 reaches at Q 8, 16, 24, HEVC needs 1-6 % more bytes, H.264 10-21 % more. SSIM
  and the noise ratio agree within 0.005 and 0.05. Protocol pre-registered and pushed before any encode.
* **Hardware (source)**: Android's CDD requires all three decoders of every handheld, hardware unstated; Chrome decodes HEVC
  only in hardware; iPhone decodes AV1 only from the 15 Pro (A17 Pro), HEVC in hardware since A9 (a 2017 talk, not a written list).
* **Licensing (source)**: AV1 royalty-free (AOM); HEVC two pools, both now one licensor, per unit; H.264 per unit after 100 000.
* **DICOM (source)**: H.264 and HEVC transfer syntaxes, 8-bit 4:2:0 YBR_PARTIAL (limited range), no monochrome; no AV1.
* **Verdict**: informs the AV1 direction, does not reopen it; HEVC is the one alternative measured that an older iPhone's
  video element would play, if that need is stated.
* Not run: the gate stops at its prerequisites in this container (client/transport/wasm/pkg missing); the change is docs and
  a lab script, comment budget ok.

**For the owner, in plain words.** We asked whether the two codecs DICOM does standardize, HEVC and H.264, would serve the
ultrasound clip's view better than AV1. On our three real ultrasound clips, at the same picture quality, HEVC files came out
1 to 6 % bigger than AV1 and H.264 files 10 to 21 % bigger, even when each encoder was given more time. AV1 is also
royalty-free and decodes in software in every browser, while Chrome plays HEVC only where the phone has a hardware decoder,
and HEVC and H.264 carry per-device patent fees. What HEVC would give is a DICOM transfer syntax and playback on iPhones
older than the 15 Pro, which have no AV1 decoder. So AV1 stays the choice; the open question is only whether older iPhones
must play the clip in the video element, which is yours to say. Limits: three short liver clips, not breast; bytes only,
no decode timing; settings at one group length.
