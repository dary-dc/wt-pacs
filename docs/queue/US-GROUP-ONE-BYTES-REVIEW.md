state: done
started: 2026-12-11 18:29 UTC
heartbeat: 2026-12-11 18:38 UTC
by: afzAKZee
outputs: claude/work-ledger docs/queue/US-GROUP-ONE-BYTES-REVIEW/ (remeasure.py, remeasure-out.txt, report-rerun.md); no PR, no fix row (no blocker)

## Resume

2026-12-11 18:38 UTC: done. Nothing to resume.

## Result

Reviewed blind: `claude/us-group-one-bytes` `9edba0065` (US-GROUP-ONE-BYTES, by 646bBL9q), against `docs/av1/encoder-settings.md` §2 and the rows.

1. **Flags (read):** `ingest/coded-frames/ingest.py` `lossy_args`, which `bytes.py` calls, is §2's invocation flag for flag (`--good --cpu-used=6 --threads=1 --passes=1 --tune=psnr --end-usage=q`, Q pinned three ways, `--deltaq-mode=0 --aq-mode=0 --denoise-noise-level=0 --lag-in-frames=0 --auto-alt-ref=0`, G as `--kf-min/max-dist` or `--kf-max-dist=0`, `--monochrome --profile=0`, depth 8), one run a group as `ingest.lossy`. G 8 is the release's default (`ingest/from-parser/README.md`: "`--group G` (8 unless given)").
2. **Sizes re-measured (measured):** my own script (`remeasure.py`, flags typed from §2, its own IVF and frame-header reader) on `usb_cine` and `uscine_crc2` at Q 8, G 1, 2, 4, 8, 16, aomenc 3.15.1 built from the pinned tarball (sha256 checked): **all 10 cells byte-equal** to the branch's rows, keyframes exactly at multiples of G. The comparison has power: `--cpu-used=5` moves G 8 by −1 287 B, dropping `--monochrome` by +17 B (`remeasure-out.txt`).
3. **Derived numbers:** `report.py` re-run on the committed rows prints `rows/report.md` exactly; the 1/G prediction (893, 613, 473 kB; ×3.1), P/K bands, PSNR deltas, equal-PSNR ratios and the download seconds re-computed by hand on spot cells: all hold. The rule (`c615ba0c9`, 17:44) precedes the first rows (`438108c15`, 17:52).
4. **No blocker.**
5. **M1** — "Each check failed on a mutant" (§Measured, Result item 1) is true of checks 1–3 only: `mutants.txt` has three mutants, and check 4 (a model miss over 5 %) is not coded in `report.py` `checks()` at all (the column is printed, nothing fails on it). Say so, or code it and mutate it.
6. **m1** — the theory's "P does not depend on the frame's place in its group, which holds at `--lag-in-frames=0`" is stated as fact and the rows contradict it: the mean inter frame grows with G (`usb_cine` 4 742 B at G 2 → 5 334 at G 16, +12 %; `usb_cine_long` 5 425 → 5 936, +9 %, *derived* from `report.md`). The model still lands within 5 %; label the assumption *theory* and name the drift.
7. **m2** — `report.py`'s `LINKS` comment pins LINK-CEILING's `floor.py` at `a2e8e167a`, where there is no `policer-10` (it is at the tip, `708615b98`: "a token bucket of 32 kB: the model takes its rate only"); and the table uses 7 of its 12 forms, where the text says "each relay form and host profile".
8. **n1** "×2.0–2.9 at the same fidelity on the cines": `uscine_crc3`'s 0.52 gives ×1.92 (Result item 3 already says ×1.9–2.1). **n2** encode CPU "G 2 84–106" against `report.md`'s 85–104 ms.
10. **Line doc**: `docs/lines/codecs.md` is on `claude/us-group-one-bytes`, a branch this review did not write and does not push (CLAUDE.md: push only your own branch); its Last verified line already names the row, and this review is recorded here.
9. **Fixtures and limits** (of this review): two of the seven sets re-coded (`usb_cine`, lossy-sourced; `uscine_crc2`, sound), Q 8 only, bytes and keyframes only (PSNR, SSIM, CPU and the Q 4/12 ladder not re-measured, read from the rows); one 4-vCPU cloud container; no phone, no decode timed.

**For the owner, in plain words**: the measurement that priced "every frame a keyframe" for the ultrasound element holds. I rebuilt the same encoder, wrote my own small script from the settings document rather than reusing theirs, and re-coded two clips (the 64-frame breast clip and a 25-frame liver clip) at all five group sizes: every one of the ten files came out the same size to the byte, with keyframes exactly where they should be. To make sure "same to the byte" means something, I changed one setting at a time and the sizes moved, so the check would have caught a wrong flag. So the headline stands: on the breast clips a group of one costs about three times the bytes of today's groups of eight (about 2.6–2.9 times at equal picture fidelity), about twice on the liver clips and a quarter more on the prostate sweeps. Nothing blocks. Three small corrections are worth making if the page is touched again: one of its four checks (the size model) was never tested on purpose as the page claims; the page assumes a "changes only" frame costs the same wherever it sits in its group, while the data show it grows about 10 % in longer groups (the conclusion is unaffected); and one link profile is cited from a commit that does not yet have it.
