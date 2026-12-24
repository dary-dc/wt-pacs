state: done
started: 2026-12-24 20:45 UTC
heartbeat: 2026-12-24 21:48 UTC
by: XvgBPSd7
outputs: claude/phone-switch-frames-owed eff81710d, PR 827

## Resume

2026-12-24 21:34 UTC: waiting on emulator run 51669513662 (b7c976153); next: its rows to raw/frames-owed-at-a-network-loss/emulator-2, page §7, PR body, done
2026-12-24 21:24 UTC: b7c976153 on demand's loss at frame 8's ask (run 1 showed the emulator's 20 ms command lost Wi-Fi before the ask); run 1 rows committed; next: emulator run 2 on b7c976153, its rows to raw/.../emulator-2, page §7, done
2026-12-24 21:13 UTC: waiting on emulator run 51666156095 (images building); next: rows into docs/client/evidence/raw/frames-owed-at-a-network-loss/, page §7, done
2026-12-24 21:03 UTC: f72fc0a72 line doc; PR 827 draft; waiting on emulator run 51666156095; next: rows into docs/client/evidence/raw/frames-owed-at-a-network-loss/, page §7, done
2026-12-24 21:02 UTC: draft PR 827 into claude/release-v0; emulator run 51666156095 in progress (mutant step green); next: its artifact rows into docs/client/evidence/raw/, page §7, client line doc (at 12 280 of 12 288 bytes: trim), done
2026-12-24 21:00 UTC: a7fa4083d workflow frames-owed-on-android.yml pushed (cell O on the emulator, two series, mutant step); next: read its run, commit rows to docs/client/evidence/raw/, page §7, gate, line doc, draft PR into claude/release-v0
2026-12-24 20:56 UTC: 4a952a94b page pre-registered (docs/client/evidence/frames-owed-at-a-network-loss.md); next: .github/workflows/frames-owed-on-android.yml, cell O in the emulator's Chrome on two series
2026-12-24 20:55 UTC: ce00bef54 view.linkOwed (client), 390d0158a cell O in viewer_cells.py, tests mutated; next: the pre-registered page docs/client/evidence/frames-owed-at-a-network-loss.md, README, then the emulator workflow
2026-12-24 20:47 UTC: branch claude/phone-switch-frames-owed at release-v0 c5089e005; next: cell O in lab/phone/viewer_cells.py (loss timed on a second DevTools connection, view read at the disable), tests, page, emulator workflow
2026-12-24 20:45 UTC: claimed. Next: the brief.

## Result

Cell O built beside S (S unchanged) on `claude/phone-switch-frames-owed` `eff81710d`, draft PR 827 into `claude/release-v0`; nothing run on a phone.
* Client: the report's `view.linkOwed`, the frames asked of the link whose bytes have not come; the report had no count of frames on the way (`held` counts decoded frames; on demand's `window` is 1). Tested, mutated.
* Driver: Wi-Fi off from a second DevTools connection as nearby's walk starts (no wait for the fill) and as on demand's frame 8 is asked; the view read once the command returns; void rule (no loss, no count, nothing owed, nearby's window in, or the owed bytes able to land before Wi-Fi's address goes at max(own rate, 44.2 Mbit/s)); `--read` gives the verdict; the run stops at 10 valid an arm. Ten mutants each fail a test.
* Page `docs/client/evidence/frames-owed-at-a-network-loss.md`, pre-registered at `4a952a94b`, its timing amended before any counted run (`dd95330fa`, `b7c976153`): Wi-Fi's address goes ~0.31 s after the command returns (derived from cell S), so the brief's "ask + 0.1 s" would lose Wi-Fi after the group is nearly in; the emulator's 20 ms command then lost it before the ask. The command now goes at the aimed moment.
* Emulator behaviour (CI runs 51666156095, 51669513662; Android 16 image, Chrome 133; behaviour only, no times): nearby valid on a 160-frame series (154 of 160 owed), void on a 24-frame one; on demand void in the final form (single-frame asks in by the read). Mutant step green.
* Problem found, its action: on the phone, on demand's 3.7 MB group sits near the void rule's edge (derived: ~1.8 MB owed at the read against 1.7 MB allowed); the page says the result reports fewer than 10 valid without a verdict; no fix row, the sitting's rows decide.
* Not run here: `scripts/gate.sh` (no wasm-pack in this container; not installed by rule); the touched suites, comment budget and line-doc size pass; the merged tree is this branch (release-v0's tip is in it).
* Client line doc trimmed to 12 285 bytes.
For the owner: the phone sitting runs cell O (~55 min, ≤ 0.65 GB mobile), command in lab/phone/README.md §Cell O.
