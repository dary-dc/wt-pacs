state: done
started: 2026-12-23 20:05 UTC
heartbeat: 2026-12-23 20:41 UTC
by: WvYdULsP
outputs: claude/native-nearby-depth 2f8e2b6ad, draft PR 778 into claude/native-first-version-trial; run 51427584719

## Resume

2026-12-23 20:26 UTC: Run 51427584719 in progress (workflow at 218c4c6f9, page at d9765dcf7); lab gate green, log on the ledger. Next: on completion download artifact native-nearby-depth into lab/switch-client/rows/2026-12-23-nearby-depth/, write §5, design.md nearby line, line doc, draft PR into claude/native-first-version-trial.
2026-12-23 20:12 UTC: Page pushed before the run at d9765dcf7 (docs/native/evidence/nearby-depth.md); workflow at 218c4c6f9 started run 51427584719. Next: wait for it (gh api repos/dary-dc/wt-pacs/actions/runs/51427584719), download artifact native-nearby-depth, commit rows to lab/switch-client/rows/2026-12-23-nearby-depth/, write §5 results, design.md nearby line, line doc, draft PR into claude/native-first-version-trial.
2026-12-23 20:09 UTC: Branch claude/native-nearby-depth from claude/native-new-connection-transfer ddf96f1a1 (PR 775 ready, the fix the theory needs): driver --depths, W-read-edge cell, nearby_depth_rows.py with mutated test pushed (0f9a095bf). Next: docs/native/evidence/nearby-depth.md (theory, protocol, N1-N4) pushed, then workflow native-nearby-depth.yml, then rows and result.
2026-12-23 20:05 UTC: claimed. Next: the brief.

## Result

NATIVE-NEARBY-DEPTH done. claude/native-nearby-depth 2f8e2b6ad, draft PR 778 into claude/native-first-version-trial. The branch starts at PR 775's reviewed tip ddf96f1a1 because the run needs the BBR fix, so PR 775's commits show in PR 778 until 775 merges.
Theory (derived from the fix's rows): a frame owed when Wi-Fi is lost is late exactly when k·P − W < φ < T_w. The floor is k = ⌈(W + T_w)/P⌉, which is 2 at P 0.937 s (W 0.627 s, T_w 0.337 s). first-version.md §2's k = 1 condition is corrected in place.
Run 51427584719 at 218c4c6f9, with the page pushed first at d9765dcf7: 144 runs on one ubuntu-24.04 runner, 0 misses, no core above 30 %. The trial's W-read seed draws no φ in the band, so a second cell (W-read-edge, φ 0.29–0.35 s) was registered before the run.
N1–N4 hold. With k = 1, a frame was late in all 10 runs inside the band, by 8–18 ms, within 2 ms of the theory, and never outside it. With k = 2, no frame was late in 72 runs, with 0.92–1.24 s to spare. The move was never late.
design.md §First version's nearby line moved: the floor is 2 ahead, below nearby's memory window (56–383 frames), so nothing is built. Open 2 is left with the move or an ask by offset only.
Scope: emulation only (R 80 ms, 20 Mbit/s, no loss, 593 KiB frames, S 0.2 s, D_rt 1–2 ms). These are not a phone's times.
Gate: the lab part is green (log on the ledger). This container cannot build the WASM client, so the product part is CI's.
No problem left to act on: one frame ahead loses only in a 27 ms band, and nearby already holds far more once it has filled.
For the owner, in plain words: when Wi-Fi drops while an image downloads, the image takes about 0.63 s to fetch again over mobile. Holding two images ahead always covered that. Holding one was late by up to 0.03 s only when the drop came in the last instant of a download. The app already holds dozens ahead, so nothing changes.
