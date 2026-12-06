state: done
started: 2026-12-06 15:26 UTC
heartbeat: 2026-12-06 15:44 UTC
by: Go1zdeNx
outputs: findings here; docs/queue/HW-CLIP-KIT-FIX-REVIEW/ (checks.md, the rgba control's summaries with the fix and reverted, the dry run's lines); docs/lines/codecs.md one entry; nothing on claude/us-element, nothing merged
## Resume
Done. Nothing to resume. No blocker: HW-WEBCODECS-CLIP (local, the phone) may run.

## Result

Reviewed blind (this session wrote none of HW-CLIP-KIT or its fix): `claude/us-element` `d6597f2d0..88fc66931` (the fix's six commits)
against B2 and M1-M4 of `HW-CLIP-KIT-REVIEW.md`. Fixtures: headless Chromium 158, 4 cores, software decode only, `uscine_crc1`-3; no
phone, no hardware decoder, no Firefox. What was run: [`HW-CLIP-KIT-FIX-REVIEW/checks.md`](HW-CLIP-KIT-FIX-REVIEW/checks.md).

**B2 closed (measured).** The forced-RGBA control on all three clips: 148 of 148 L frames exact with the fix, 0 of 148 with `GREY420`
reverted, every one counted apart as the range expansion. The choice (BT.709 in ingest's 4:2:0 grey, every caller) checked against
what reads it: the codec string and two matrix checks that apply only to 4:4:4 or non-grey; the product's 4:0:0 untouched. Cost +3
bytes a sequence header, now **measured** (L +63/+75/+84 over 21/25/28 frames).
**M1-M4 closed.** `hwclip.sh dry` green on three clips from a fresh worktree (7 min 36 s with the build); `lossy_test.py` and
`hwclip_test.py` green; 10 reading mutants, 1 ingest and 1 page mutant re-run, all killed.
**N1 (nit).** `judgeRound`'s fill of a stopped run's frames works (a run cut to 3 of 21 frames is caught) but no standing check
exercises it: removed, the dry run stays green. **N2 (nit).** The 4:2:0 grey form's codec string changes (`.01.01.01.1`); not named
in `payload-format.md`'s section. Not run here: `scripts/gate.sh` (`wasm-pack` missing); the personal-path failure of
`lab/element/colour.sh` the fix reported stays another row's.

For the owner, in plain words: the fix makes the converter stamp a "this is standard HD colour, full range" label into the grey
ultrasound stream, so a phone that hands pictures back as colour does not stretch the grey levels. I checked it on all three clips
by forcing that colour path on the laptop decoder: with the label every picture matched the original exactly, without it none did,
and the tool named the stretching as the cause instead of calling the decoder wrong. The label costs 3 bytes per stream header. The
other gaps (lost frames, the controls on both arms, the timing checks) are closed and each check failed when I broke its code. No
blocker: the phone test can run. No decision is asked.
