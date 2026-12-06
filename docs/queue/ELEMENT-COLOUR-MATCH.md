state: done
started: 2026-12-06 09:11 UTC
heartbeat: 2026-12-06 10:16 UTC
by: f6m3TgW7
outputs: claude/us-element 95d3f2973 (protocol a137105cf; probe f76235424; rows e3d3fb80b; results 95d3f2973); no PR (the branch's rows are not merged)
## Resume
Done. Rerun from a fresh checkout: lab/element/colour.sh dry (Firefox needs PLAYWRIGHT_BROWSERS_PATH, lab/element/README.md). Owed: colour.sh phone (not run); usb_cine_rgb (zenodo 504). Review appended: ELEMENT-COLOUR-MATCH-REVIEW.
## Result
docs/video-containers/evidence/element-colour-match.md (measured, headless Chromium 158 and Firefox 155, software decode and compositing; uscine_crc1 grey cine, usrgb_crc and usrgb_apollo colour stills coded as 8-frame clips; usb_cine_rgb not run; no phone).
- The element's decode equals dav1d's (Chromium's VideoFrame planes, |d| 0); the jump is the engine's YUV to RGB step. Both rounds byte-identical; canvas and VideoFrame captures agree.
- Range: Chromium honours full range only with a colour description and colr box; without it (the product's 4:0:0 form included) it reads limited range: darks crushed, highlights over 235 clipped, mid-tones up to 22 codes off (p99 dE00 4.4). Firefox 155 read every full-range form as limited and refused 4:0:0 and 4:4:4. Limited-range forms played right in both.
- Grey played right: element = stored (lossless exact; Q 8 within 8 codes); our painter paints stored + 1 from the series' window 127/256, so every swap brightens one code (dE00 p99 0.4-0.8; on a calibrated display about 2.8 JNDs: unresolved).
- Colour 4:2:0, any matrix or signalling: coloured marks and Doppler change visibly on the swap (inside the colour p99 dE00 13-20, largest 47-56; up to 255 codes); 4:4:4 lossless within 2 codes (Chromium only). BT.709 or BT.601 made no difference when signalled.
- Theory labelled: dE00 1 as the visibility rule is not a quoted source.
For the owner, in plain words: swapping a paused video frame for the exact frame jumps for two reasons, both in the browser's last step that turns coded samples into screen colours. If the browser is not told, or ignores, that our samples use all 256 levels, it assumes TV levels 16-235 and crushes darks and clips highlights; coding the view at TV levels is the form both browsers read right, at about 36 fewer grey levels. And 4:2:0 keeps colour at half resolution, so coloured marks and Doppler blur in the video and snap sharp on the exact frame; 4:4:4 avoids it but Firefox would not play it and phones rarely decode it in hardware. Our own grey paint also adds one level from the series' window on every swap. Nothing here ran on a phone.
Decision for the owner (none forced; for protocol B's forms): code the element's grey forms limited range, or full range with the colour description written, before the phone run; the product's 4:0:0 view form as written would be stretched.
