state: done
started: 2026-12-06 13:46 UTC
heartbeat: 2026-12-06 14:06 UTC
by: aqLAYZKG
outputs: findings here; docs/queue/HW-CLIP-KIT-REVIEW/ (checks.md, the stand-in adb, summaries); B1 fixed on claude/us-element (a6d9584c8); HW-CLIP-KIT-FIX and -FIX-REVIEW appended (B2, M1-M4), HW-WEBCODECS-CLIP now needs the fix review; docs/lines/codecs.md one entry; nothing merged
## Resume
Done. Nothing to resume. Blocker B2 open: HW-CLIP-KIT-FIX carries it, with M1-M4.

## Result

Reviewed blind (this session wrote none of HW-CLIP-KIT): `claude/us-element` `419c88f01..2b42b84f8` against
`docs/design/us-element.md` §5, line by line. What was run, with its fixtures and limits: [`HW-CLIP-KIT-REVIEW/checks.md`](HW-CLIP-KIT-REVIEW/checks.md)
(headless Chromium 158, 4 cores, software decode only, `uscine_crc1`-3; no phone, no hardware decoder).

**Holds.** The arms and their order (H S S H, a fresh worker and decoders a run, 8 rounds a clip and form); the exactness pass; V's
rule (the round's first software run as reference, judged only where its chroma is all 128); the paced run (fed at k/32 s from a
timer, due two periods later, the run's first frame left out, fed more than a period late counted late and apart; n = 3 504 as §5
writes); the log's attribution by wall clock and the hardware round's rule; the verdict's tiers. The ingest's lossy 4:2:0 form:
claims in `lossy_test.py` green, four mutants of mine killed. `hwclip.sh dry` re-run green with the kit's counts. The phone path
(adb, the intent and its quoted `&`, logcat, the battery) run end to end through a stand-in adb: green, every round read *not
hardware* on software log lines, as it should.

**B1 (blocker, fixed here).** From a fresh checkout the documented command fails: `hwclip.sh` passes the relative
`BUILD=ingest/.build` to `tools.sh`, whose meson refuses a relative prefix after aom is built; the next run sees `aomenc` and skips
the build. Fixed on `claude/us-element` (a6d9584c8): `BUILD` made absolute, the guard also on `payload/libdecode.so`; `hwclip.sh dry` then green from a worktree with no build, the README's relative `BUILD` as given (build and run 3 min 22 s).

**B2 (blocker, HW-CLIP-KIT-FIX).** The RGB branch, the path a phone's hardware frames are predicted to take, misjudges exact frames.
Forced on software frames: 0 of 148 L frames exact, R = (Y - 16) x 255 / 219 (the full-range stream, no colour description, read
as limited range); with BT.709 written in the stream, 42 of 42 exact (**measured**, headless, software frames, one patch not committed).
On a phone the verdict would read *not exact* for a decode that may be exact.

**M1.** Missing frames and failed readbacks are not counted and do not stop a *yes*. **M2.** On the phone `?mutate=plane` passes on
software-arm frames alone. **M3.** Reading mutants survive: non-hardware rounds counted beside hardware ones, the 1 % edge,
`OMX.google.*`. **M4.** Page mutants survive: the paced run fed at a third of the rate (124 of 124 late, every dry claim green), the
key flags after the first loop. **Nits.** The README names neither meson nor the Python needs (`pydicom`, `numpy`, `xxhash`); the
ingest's refusal of non-neutral chroma is reached by no test data; a frame's readback format is not recorded.

**Cannot be tested before the phone**: a hardware decoder, real decoder lines in the log, Chrome's own intent handling on the phone,
the GPU's conversion of a hardware frame. What would come closest: HW-CLIP-KIT-FIX's forced-RGBA control, run first on the phone.

For the owner, in plain words: the tools for the phone test of the ultrasound clips were checked by re-running them and by breaking
them on purpose. They mostly do what the plan says. Two things would have spoiled the phone session. First, on a machine without the
codec build, the setup command failed half way and then believed itself done; that is fixed. Second, and more important: a phone's
chip usually hands back its pictures already turned into colour (RGB), and the tool then compares the red channel with the original
grey. We forced that path on the laptop's own decoder and the browser stretched the grey levels (it assumed the "TV" range 16 to
235 instead of 0 to 255), so perfect pictures read as wrong by up to 20 levels on 43 % of pixels. Writing the colour standard into the
stream made all 42 pictures match exactly. A fix row now does that properly, adds a check the phone runs first, and closes four
smaller gaps; the phone test waits for its review. No decision is asked.
