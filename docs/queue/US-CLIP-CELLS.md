state: done
started: 2026-12-06 17:42 UTC
heartbeat: 2026-12-06 18:26 UTC
by: stuaqt7M
outputs: claude/us-clip-cells ed2e6260f (from main ab2cc0fb0; no PR, the row names none; not merged): docs/client/evidence/clip-delivery-by-rate.md (protocol 5389e6c48, amended 2e5e3ecd7 before the timed run; results §3, colour §4, plain words §5); lab/clip-switch/ (cell.mjs, summary.mjs, summary.test.mjs in the gate, rows/); lab/viewer/check-view.js and check-page.js an `arrivals` phase; docs/lines/codecs.md one entry; gate --quick green here (US-CLIP-CELLS/gate.log; skips: the decoders' rebuild and absence checks by --quick, native checks, stacks end to end, the viewer's cross-codec arm, the web host's check); US-CLIP-CELLS-REVIEW appended
## Resume

Done. Scope: docs/reviews-2026-11-27.md section 5 item 8 names us-dbt-carry items 4 (the clip's switch, a cell) and 6 (the colour
view's sizing). Item 6 was answered since by COLOUR-PIXELS, COLOUR-VIEW-MEASURE and COLOUR-VIEW-REVIEW: cited, not measured.

## Result

Labels: *measured*, *derived*, *theory*, *source*. Fixtures: `uscine_crc1`-`3` (sound, grey liver, one scanner, 21-28 frames, 552 x 421,
32/s) and `usb_cine` (lossy-sourced breast, 64 frames, 25/s, function check only), made by `main`'s demo-series.sh; one 4-core cloud
host, headless Chromium 158, software decode; `link_impair.py` 19 ms one way, deep queue, no loss, 7.8-36.5 Mbit/s (under its 100 Mbit
ceiling); 160 loads plus 30 rerun for three VOID cells, 40 left out (all VOID), none failed.

1. Above G* = exact frame bytes x clip rate (18.1-18.3 Mbit/s) the exact series alone plays from its first frame: wait 0-37 ms at
   1.25 and 2 x G* (*measured*). Rule 1 holds. The view starts 34-60 ms sooner and shows no exact frame.
2. At 0.5 x G* the exact series stalls 427 and 658 ms in all (65 %, 75 % of the clip), the view 42 and 50 (*measured*, two clips;
   the third VOID twice: *not known*). Rule 2 holds on two of three.
3. At 0.8 x G* the exact series waits only 33-83 ms where the in-order model predicts 155-210 (0.2-0.4 of it): rule 3 fails; the
   threshold is about a fifth lower than theory on these clips. Mechanism (*theory*, consistent with the rows, not isolated): several
   frames in flight give a lead the model leaves out.
4. The colour view's sizing: 0 of 182 archive clips grey in truth; the 4:2:0 colour form not worth building (the colour rows):
   colour clips stay exact only.
5. Not built and not timed: the view first with the exact clip behind it, unasked. Not run: a phone, a lossy link, a long clip.
6. No owner decision: the switch's form stands as theory now measured; its threshold's factor is the review's to check first.

For the owner, in plain words: an ultrasound clip is played, so the question is when it can play without stopping. Above about
18 Mbit/s the exact clip alone plays at once, and the preview would only win a few hundredths of a second; at half that the exact
clip would stop for about half a second in all and the preview would not. Because our downloader asks several frames at once, the
exact clip already plays almost smoothly at 0.8 of that rate, so the simple rule is right in shape and a little too cautious. One
computer, a clean emulated link and three short grey liver clips; not a phone or a breast clip. The colour half was answered by the
colour rows: colour clips stay exact-only.
