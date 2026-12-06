state: done
started: 2026-12-06 12:36 UTC
heartbeat: 2026-12-06 13:17 UTC
by: gg97csX5
outputs: claude/us-element 2b42b84f8 (from 419c88f01: 087709f04 ingest, 1c7b66b3e probe, 0feb9a93d dry rows, 2b42b84f8); no PR (the row names none), not merged; HW-CLIP-KIT-REVIEW appended at 99cba2cff; docs/lines/codecs.md here
## Resume
Done. Nothing owed by this row. To re-run: BUILD=ingest/.build DATA=target/data lab/devices/hwclip.sh dry (about 5 min with the forms cached; the lossless forms take a few minutes each to encode the first time).
## Result
Built on `claude/us-element` (`2b42b84f8`), nothing in the product, nothing measured on a phone.
* `--lossy Q G` honours `--grey8 420`: 8-bit grey as 4:2:0, chroma 128, full range (no `--monochrome`); 10-bit stays 4:0:0, as the lossless form.
  `lossy_test.py` (gate) claims it, the stream read by the client's own sequence parser; 4 mutants killed. `uscine_crc1`-3 coded clean:
  every V frame decoded with neutral chroma (**measured**, dav1d at ingest), 289-406 kB a clip at Q 8 G 8 against 1.34-1.79 MB lossless.
* `lab/devices/hwclip.sh phone|dry` (+ `hwclip.py`, `hwclip.html`, `hwclip.js`, `hwclip-worker.js`): protocol A as §5 writes it, A B B A,
  8 rounds, exactness pass, V judged against the round's first software run where its chroma is all 128, the paced run (fed at k/32 s,
  due two periods later, first frame left out, fed late counted apart), `adb logcat -v epoch` attributed per run by wall clock, the
  battery's temperature each round, `?mutate=plane` before the rounds count. `hwclip_test.py` (gate) holds the reading: 8 mutants killed.
* Dry run green (`lab/devices/rows/hwclip-dry-2026-12-06/`; headless Chromium 158, 4 cores, **software only**, `uscine_crc1`-3):
  `prefer-hardware` refused (`OperationError`) in every run; with `no-preference` standing in, 296 L and 296 V frames judged, all exact,
  V's chroma 128 in every software frame, `fullRange` true, 0 of 876 paced frames late. 5 page mutants killed.
* Not tested: a phone, a hardware decoder, real device-log lines, `adb`, Chrome opened by intent, an RGB frame's luma.
* Gate `--quick --no-browser` stops on `lab/devices`-unrelated `lab/element/colour.sh:8` (a `$HOME` default, ELEMENT-COLOUR-MATCH's,
  `95d3f2973`); with that line patched locally and not committed, every other step green (619 s). That line wants its row's fix.

For the owner, in plain words: the phone test of "can the phone's own AV1 chip decode an ultrasound clip, pixel-exact, fast enough to
play it" now has its tools. The clips had to be re-encoded in a form a phone chip accepts (grey written as colour with flat colour
planes), which the lossy encoder could not do before; it can now, and a test proves the frames come back grey and close. The probe
decodes each clip again and again with the chip asked for and with software, alternating so heat falls on both, checks every frame
against the original or against the software's own picture, and plays the clip at its real 32 frames a second to count frames that
arrive too late. The page cannot tell whether the chip was used, so the laptop reads the phone's system log for the decoder's name.
In the container there is no chip: the "hardware" request was refused every time, as expected, and with software standing in every
frame matched. What it shows on a phone is HW-WEBCODECS-CLIP's question; HW-CLIP-KIT-REVIEW reads this first. No decision is asked.
