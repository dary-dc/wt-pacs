state: done
started: 2026-12-23 12:53 UTC
heartbeat: 2026-12-23 15:43 UTC
by: EQ7m4U4X
outputs: claude/release-emulator-check cf31bcd8d, PR 749

## Resume

2026-12-23 15:34 UTC: waiting on the gate at cf31bcd8d (run 51364889699; deploy green). Then ledger.py done with /tmp result
2026-12-23 15:10 UTC: verdict pushed (5ca6d9ff5), personal-path gate fix cf31bcd8d, draft PR 749 into claude/release-v0, fix row WIFI-LOSS-WEBSOCKET-FIX appended (8a656f406). Next: read the gate on cf31bcd8d; cancel the needless release-on-android rerun once its emulator step passes; ledger.py done
2026-12-23 15:07 UTC: counted run's rows committed. One fault at release: wifi:on-demand round 1 no_error (stale 'Failed to fetch dynamically imported module ws-session.js; asked again'); cause derived: downloader.js lost() flips to the WebSocket on a silent session at Wi-Fi loss. Next: verdict on the page, fix row + review on the queue, line doc, draft PR
2026-12-23 14:46 UTC: counted run 51349515684 still in its visits. Next: as before
2026-12-23 14:16 UTC: counted run 51349515684 in its visits (66 units). Next: as before: download artifact, commit rows, verdict, fix row
2026-12-23 13:56 UTC: counted run 51349515684 (ROUNDS 3) on e2c9d6f07, page at c96b0b9e6 corrected 5b49720cf; setup run 2 saw release wifi:nearby stall (WebSocket session reset, no re-dial). Next: wait for 51349515684, download its artifact (gh api runs/51349515684/artifacts), commit rows under docs/client/evidence/raw/release-on-an-android-emulator/, verdict, fix row if a fault
2026-12-23 13:36 UTC: setup run 2 (51341554623, ROUNDS 1) past the certificate route, in the visits. Next: read it, fix, set ROUNDS 3 for the counted run
2026-12-23 13:16 UTC: setup run 1 failed at a script's mode (fixed 0afa57df0); setup run 2 running. Page pre-registered at c96b0b9e6 (docs/client/evidence/release-on-an-android-emulator.md). Next: read setup run 2, fix, set ROUNDS 3 for the counted run
2026-12-23 13:05 UTC: setup run 51339264474/51339264787 (release-on-android, ROUNDS 1) on 178c5ddf6: lab/release-on-android/ + .github/workflows/release-on-android.yml. Next: read the setup run (gh api runs/51339264787/jobs), fix, write docs/client/evidence/release-on-an-android-emulator.md (pre-registered), set ROUNDS 3, push = counted run
2026-12-23 12:57 UTC: branch claude/release-emulator-check at 19b9465fa pushed. Next: the pre-registered page docs/client/evidence/release-on-an-android-emulator.md, then lab/android-release/ driver and .github/workflows/release-emulator-check.yml; setup runs, then the counted run
2026-12-23 12:53 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23; gate and deploy green at cf31bcd8d (run 51364889699). `claude/release-emulator-check` (19b9465fa plus the cell), draft PR 749 into `claude/release-v0`. Page: `docs/client/evidence/release-on-an-android-emulator.md`, pre-registered at `c96b0b9e6`, corrected before the count at `5b49720cf`; rows in `raw/release-on-an-android-emulator/counted-51349515684/`.
Measured, CI run 51349515684: the release's and `0318beb2d`'s images built from source, the viewer in the Android emulator's Chrome 133 and the runner's Chrome 158, three seeded rounds, 66 units, 84 visits, no void.
Every frame of every visit passed its XXH3 digest in every arm. Cold open, a jump and a scroll in each of the four presets, and the WebSocket fallback (UDP dropped, then back, the host forgotten by the probe) pass 3/3 on the emulator as on the runner. `0318beb2d` has no fallback and fails UDP-dropped, as predicted.
One fault, new in the release: Wi-Fi's loss silences the session and the silent-session rule (`client/transport/downloader.js` `lost(true)`) moves the page to the WebSocket. Once, its module fetch failed with the network down and left a false error on the status line (release wifi:on-demand, 1 of 3 rounds; 1 of 6 Wi-Fi visits). A setup run, not counted, showed the page stalled after that WebSocket was reset. Cause derived from code, not measured.
Fix row WIFI-LOSS-WEBSOCKET-FIX and its review appended to `queue-measure-2026-12-22.md` (8a656f406). One line in `docs/transport/design.md` §Open, the fallback item.
Limits: one emulator image, software GPU, the emulator's NAT for both networks, one synthetic 160-frame series, an SPKI flag for the page and a pinned hash for WebTransport (unlike a deployment); no time is read; the desktop has no Wi-Fi arm.
For the owner: the release behaves on Android as on a desktop and shows every picture bit for bit, except that dropping Wi-Fi moves the page onto the WebSocket. Once that left a false error, and once in a trial run the page stopped loading. Hold Wi-Fi switching on the phone until the fix row lands; everything else can go ahead.
