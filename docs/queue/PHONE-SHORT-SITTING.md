state: done
started: 2026-12-22 14:48 UTC
heartbeat: 2026-12-22 15:06 UTC
by: 25aWY7i9
outputs: page ledger 2a07b316e; claude/phone-short-sitting 524e57ed0, draft PR 627

## Resume

2026-12-22 15:03 UTC: Page pushed ledger 2a07b316e. Branch d98510324. Running: desktop dry run of cell S (/tmp/claude-0/dry). Next: dry-run result into the README, comment budget + gate --quick, line doc, draft PR into claude/release-gather-studies, done.
2026-12-22 14:58 UTC: Pushed 7c078deae: G1 --cert/--key, phone.py --conditions/--arms, viewer_cells.py cell S, each tested and mutated. Next: desktop dry run of S if the container builds it; the page docs/queue/PHONE-SHORT-SITTING/page.md on the ledger.
2026-12-22 14:55 UTC: Pushed cfb3cb4a4 (dev-server --cert/--key, G1) and phone.py --conditions/--arms on claude/phone-short-sitting. Next: viewer_cells.py cell S (nearby vs on-demand, Wi-Fi off 8 s/on 20 s during f937), then the page.
2026-12-22 14:49 UTC: Claimed 14:50. Plan is the brief's. Next: claude/phone-short-sitting from origin/claude/release-gather-studies 55da266aa: (a) dev-server.py --cert/--key (G1), test; (b) viewer_cells.py cell S (nearby vs on-demand, Wi-Fi off/on by adb), test; then page docs/queue/PHONE-SHORT-SITTING/page.md on the ledger.
2026-12-22 14:48 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. Page `docs/queue/PHONE-SHORT-SITTING/page.md` (ledger 2a07b316e): six sittings of 60–120 min, each complete by itself, about 9.3 h and 10.4 GB of mobile (derived, upper), about 16 GB with one rerun of each; one table of sitting, minutes, GB, decision. Sitting 1's viewer cell is pre-registered there (predictions, decision rule) before any row.
Order: 1 checks (`mobile_data_always_on` as found; the cellular network's end after Wi-Fi returns, AOSP `DEFAULT_LINGER_DELAY_MS = 30_000` quoted) and the product's viewer, nearby against on-demand, 10 pairs across Wi-Fi lost and back, with the probe and local links; 2 browser switch (§7 as written); 3 native; 4 fill, decode and memory, W3; 5 viewer cells; 6 HTTP/3 only on HTTP3-SWITCH-EMULATED's yes.
No cell dropped whole. Native cut by §5.3's own rule to pace-1, fill-1, pace-0 × D1, E-os, 12 rounds: 72 of 192 cycles (~67 min, 1.6–2.4 GB); C0, E-err and fill-0 enter no rule; verdict provisional until I5–I8 (G5). EMULATOR-DATA-OFF's results cited: order behaviour from the emulator, times only from the phone.
Tools, `claude/phone-short-sitting` 524e57ed0, draft PR 627 into `claude/release-gather-studies`: `dev-server.py --cert --key` (G1; handshake off the accept loop); `viewer_cells.py` cell S; `phone.py --conditions --arms`. Each tested and mutated (9 mutants killed); cell S's desktop dry run green on both hosts (behaviour only).
Found: the run sheet's step 4 names `--series dbts_b1`, the exact series' id on the deploy; the view is `dbts_b1-q8-g8` (read, not tried); corrected in this page's sitting 5.
Waits on: review of PR 627 (B2, B3, B7), NATIVE-HARNESS-CLOSE-FIX-REVIEW (B6: the run sheet's switch client closes before it dials), GATHER-STUDIES-REVIEW (B4).
Not run: `scripts/gate.sh` stops at the WASM prerequisite here (log docs/queue/PHONE-SHORT-SITTING/gate.log); nothing on a phone or the lab host.
Fixtures: one cloud container, headless Chromium, a 20-frame synthetic pair; no time quoted.
For the owner: the phone work is now six separate evenings of one to two hours, about 10 GB of mobile data in all, well under your 25 GB. The first evening shows whether the real viewer ever stops on your phone when Wi-Fi drops while you read, on the default setting and on "On demand".
