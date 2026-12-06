state: done
started: 2026-12-06 14:36 UTC
heartbeat: 2026-12-06 15:09 UTC
by: cSDCtqqo
outputs: claude/us-element d6597f2d0, 0a3eb149f, ea2059bc5, 64f06e555 (rows lab/devices/rows/hwclip-dry-2026-12-06-fix/, mutants.txt), the README commit, 88fc66931; no PR (the brief names none); nothing merged; docs/lines/codecs.md here
## Resume
Done. Nothing to resume. HW-CLIP-KIT-FIX-REVIEW is next (reads claude/us-element 2b42b84f8..88fc66931 minus the other rows' commits).

## Result

Fixtures and limits: headless Chromium 158 in the container (4 cores), software decode only, uscine_crc1-3 (552 x 421, 21/25/28 frames,
8-bit grey); no phone, no hardware decoder, no Firefox run. Coders built from this worktree with ingest/tools.sh.

**B2, where the setting lives: ingest, for every caller of the 4:2:0 grey form** (ingest.py GREY420: BT.709 primaries, transfer and
matrix beside full range, lossless and lossy). Read first: the client reads only seq.range and the layout from this form (av1-payload.js,
av1-webcodecs.js grey(), av1-dav1d.js), cp 1 tc 1 mc 1 collides with nothing (identity is 1/13/0); the Rust ingest has no 4:2:0 form, so
the byte-identity check is untouched; the element path needs the same description (us-element-exact.md, A's condition). Removes nothing:
no code path, and no inverse mapping in the probe. Planes and digests unchanged; +3 bytes a sequence header (*derived*). Firefox's BGRX:
R = Y still at full range with mid-grey chroma (*derived*, not run). Not in the product's default (4:0:0), so no timing was owed.
**Measured**: with it, the rgba control read 42 of 42 software L frames exact as RGBA; the same forms without it, 0 of 42, all 42 within
rounding of R = (Y - 16) x 255 / 219 (Chromium rounds a few x.5 values down, so the match is within 0.6 of a code, clamped).
**The control** ?readback=rgba runs first on the phone, then ?mutate=plane, then the rounds; each frame records its readback format; a frame
off by the expansion is counted apart and the verdict reads "read as limited range", not "not exact".
**M1** missing frames (an errored run's included) and failed readbacks counted on both arms; any in a counted round makes the verdict
"incomplete". **M2** the plane control needs judged frames on both arms (the dry run stands no-preference in). **M3** the 1 % edge, one
hardware round alone counted, OMX.google.* tested. **M4** the dry run claims no frame fed late and the paced key marks as the exactness
pass's. **Nits**: the README names meson and the Python needs.
Checks: hwclip.sh dry green from this fresh worktree (every control); lossy_test.py green; 9 reading, 5 page and 1 ingest mutants killed
(mutants.txt). scripts/gate.sh --quick green (55 steps, 686 s, the browser steps run; skipped as listed there) **only with
lab/element/colour.sh's $HOME/data defaults patched locally**: that file (ELEMENT-COLOUR-MATCH, 95d3f2973) fails the personal-path
check on claude/us-element, not this row's and not fixed here: its owner or the review should fix it.

For the owner, in plain words: a phone's video chip usually hands its pictures back already turned into colour, and the probe then
compares the red channel with the original grey. Without a label saying which colour standard the stream uses, Chrome assumed the
"TV" range and stretched every grey level, so perfect pictures looked wrong. The ingest now writes that label (BT.709) into the
grey-as-colour form for every user of it. It is a few bytes, the pictures themselves are unchanged, and the video-element path needed
the same label anyway. Before the real test, the phone now runs a check that forces this colour path on its software decoder: every
frame must come back exact, or the hardware results are not trusted. If a hardware frame is off only by that stretching, the
tool says so rather than calling the decoder wrong. The review's four smaller gaps are closed, and each new check was shown to fail
when the code it guards is broken. No decision is asked.
