state: done
started: 2026-12-04 18:26 UTC
heartbeat: 2026-12-04 18:56 UTC
by: SbzevHzA
outputs: findings here and in docs/queue/PHONE-BUILD-M5/pr-body.md §Review; logs in docs/queue/PHONE-BUILD-M5-REVIEW/; reviewed claude/phone-build-m5 at 52853819c; no PR (opening it was refused to this session); not merged; for the next release
## Resume
Done, no blocker. Owed by someone allowed to: open the draft PR from claude/phone-build-m5 into main with
docs/queue/PHONE-BUILD-M5/pr-body.md (its only conflict with main: docs/lines/client.md). Not merged: no PR, and the
newest rule (Amendments 16, 17) keeps a reviewed row on its own branch, for the next release. The line doc
(docs/lines/client.md) is on the author's branch, which this session does not push (CLAUDE.md: push only your own branch).
## Result
Taken past its latest (12-04 12:00) without its need: the PR was never opened, and opening it into main was refused to
this session too. Reviewed the branch itself, 52853819c (3 commits; base c5b811b9b, in main).
1. Rebuilt (measured, this container: 4 cores, headless Chrome for Testing 158.0.8127.88, SwiftShader, software only):
   ingest/tools.sh, lab/av1/fetch_data.sh dbts_b1 (50 frames 2560x3328, 10-bit, SHA-256 checked), then
   make_hw_units.py: dbts_b1-forms.sbnd 31 097 114 B in 118 s, units 2 118 415 / 1 300 966 / 2 117 624 B, lumas 17.0 and
   8.5 MB, frame 25 of 50: the PR's numbers. make_hw_units.py BUILD regenerates hw-units.json's 9 units identical but for
   the stale codec field the PR already names.
2. hwdecode.test.mjs: as written all PASS, paint SKIP (204 s); FORMS_DIR all PASS, paint SKIP (375 s). WebGL2 here: 191
   levels (g10f, g10), 164 (g8f); prefer-hardware unsupported (no device); g10 (4:0:0) comes back I420P10, chroma unjudged.
3. Mutants on the bundle: source ignoring the bundle's luma -> 2 claims FAIL (source digests, exact luma): killed.
   Every strip read from row 0 -> all PASS: survives, as the PR says; its WebGL2 reading falls to 1 level, 5 527 827 of
   8 519 680 exact (the breast's dark background stays "exact").
4. Decoders' rebuild (the gate step the author lost to Docker Hub's 429): Docker Hub answered 429 here too; the same
   digest (sha256:7c7b2c96...) pulled from Docker Hub's public mirror, pins.sh pointed at it locally and restored:
   "rebuilt to the committed bytes". The PR touches no decoder.
5. Judgement on the strip read-back: not a blocker. readRed is right by reading (bottom-up rows, same index as one whole
   read; last strip clipped), the author compared it to a whole read in 24 of 24 cells, and the probe decides nothing on
   its own. But the read-back carries the cell's very answer (how many levels reach the painter) and a break reads as
   "1 level" with every claim green. Should-fix S1 for the next touch: one standing claim that the strips equal a whole
   read on the 256x256 units (1 MB there), or at least that no decoded frame's WebGL2 read-back has a single level.
   Nits: N1 README's "built in 140 s" (118 s here; host-bound, fine); N2 deploy.sh does not build the bundle, the README's
   command must run before "deploy.sh up" (it says so).
Fixtures and limits: one slice (25 of 50) of one DBT volume (dbts_b1, EA1141, CC BY 4.0); lossless units only; software
paths in one headless Chrome on a container; no phone, so the cell's question is untouched.
For the owner: this branch lets the phone kit ask a phone's own AV1 hardware decoder to decode a real DBT slice at full
size and count how many brightness levels reach the screen's painter. I rebuilt everything from scratch and got the
author's numbers; the checks catch a wrong source picture, but one part (reading the painted picture back in strips,
needed because the whole picture at once is 136 MB) is not watched by any check: if it broke, the phone would report
"1 level" and the test would still pass. It is correct today, so this is a note for later, not a stop. Nothing in the
product changes. It still needs someone to open its pull request; it goes with the next release, not this one.
