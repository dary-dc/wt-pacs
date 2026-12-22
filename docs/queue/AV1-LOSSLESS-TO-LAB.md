state: done
started: 2026-12-22 20:59 UTC
heartbeat: 2026-12-22 22:25 UTC
by: HeDsPBju
outputs: claude/av1-lossless-to-lab bb2922223, PR 675

## Resume

2026-12-22 21:58 UTC: Run 51176663035 failed on the native window (an 8-bit frame in a 16-bit series), fixed; CI run 51180387255 in progress
2026-12-22 21:39 UTC: Run 51173578562 failed on same_test (lossless call), fixed; CI run 51176663035 in progress
2026-12-22 21:24 UTC: Run 51171906140 failed on check_links only (3 paths), fixed at 9915a89c0; CI run 51173578562 in progress; next: read it, fix, drop the workflow, draft PR
2026-12-22 21:16 UTC: CI run 51171906140 (one-off gate + mutants) at dcfc34a6a in progress; next: read it (gh api runs/51171906140), fix, remove the workflow, line doc, draft PR into claude/release-v0
2026-12-22 21:15 UTC: Pushed b34edb8d1 (the move, all three areas); next: one-off CI gate workflow on the branch, read it, line doc, PR
2026-12-22 21:04 UTC: Fixture grey420.av1 pushed; three forks editing ingest/lab (A), browser client (B), native client (C); next: review, commit, one-off CI gate workflow
2026-12-22 21:02 UTC: Pushed branch (merge of av1-unused-out) and docs/queue/AV1-LOSSLESS-TO-LAB/paths.md (99994be5d); next: ingest to lab, JS client, native client refusals
2026-12-22 20:59 UTC: Branch claude/av1-lossless-to-lab made locally (release-v0 + av1-unused-out merged); next: inventory lossless AV1 paths
2026-12-22 20:59 UTC: claimed. Next: the brief.

## Result

Done. `claude/av1-lossless-to-lab` `bb2922223`, draft PR 675 into `claude/release-v0` (PR 643's branch merged in); inventory `docs/queue/AV1-LOSSLESS-TO-LAB/paths.md`.
Inventory (read from the code): the lossy view, from both ingests, is grey 4:0:0 at 8 or 10 bits, no split, one unit a frame. It shares none of the split, the colour transforms or the 12-bit decode, so all three went with the route; nothing shared stayed.
Moved: the lossless planning and encode to `lab/av1/tools/lossless.py`, with `make_golden.py` and `merge_test.py`. `from_dicom.py` is HTJ2K only; `--grey8 420` and `decode.cpp`'s 4:2:0 grey are gone.
Browser and native clients refuse by name: split, rct, depth 12, three planes, a non-4:0:0 layout, and a codec-av1 series without `lossy`. Diff vs `524e57ed0` on client+ingest: +492 −1646 lines (444 files, 270 matrix fixtures among them).
Review m1–m3 closed: m1 and m2 tested; m3's tool names its commit.
Measured (behaviour, nothing timed): CI run 51180387255 at `7c3ffca03`, a one-off copy of gate.yml's gate job, now removed. GATE OK in 1127 s, only the allowed skip; five mutants killed (decode.cpp 4:2:0 as grey, native split, native series, ingest refusal, dav1d any layout).
Fixtures: committed 16×16 probes, 64×48 golden payloads, `grey420.av1`, and `g8x20` (regenerated here with the container's libaom). The native window check now paints g9/g10 and an HTJ2K colour frame; its old |Δ| figures are not rerun.
Left as is, with reasons: the dav1d WASM still decodes 12-bit and 4:4:4 (the JS refuses those before it; a rebuild buys nothing). Four finished lab protocols read removed paths and run at their own commits. The phone run is dropped from COMPLEXITY-SUMMARY's list; the phone sitting never listed it.
For the owner: the product now makes and shows only HTJ2K and the visually lossless AV1 view. If anyone hands it a lossless AV1 series, it says so plainly instead of trying to show it. The lab can still make and check one. A blind review (AV1-LOSSLESS-TO-LAB-REVIEW) is next.
