state: done
started: 2026-12-25 23:39 UTC
heartbeat: 2026-12-26 00:14 UTC
by: Gx75pqPN
outputs: claude/reconnect-keeps-dead-wifi, 099f0482b, PR 945

## Resume

2026-12-26 00:13 UTC: waiting on run 51867649904 (cell NQR+NQM x5); then artifact -> docs/native/evidence/reconnect-after-a-loss/run-51867649904-093af25fa/, §6, PR.
2026-12-26 00:02 UTC: line doc pushed 471dcccdc; gate --parts lab,native green (product part: wasm-pack missing in container, not installed); switch-client suite run 10x by hand (the gate does not run it). Waiting on run 51867649904.
2026-12-25 23:59 UTC: page pushed 659a94330 (protocol before runs); cell counted at 093af25fa, run 51867649904 (workflow reconnect-keeps-dead-wifi.yml). Next: wait for it (gh api runs/51867649904), fetch artifact, commit rows under docs/native/evidence/reconnect-after-a-loss/, write §6, PR draft into claude/native-first-version-phone-arm, B3 line on the ledger page.
2026-12-25 23:53 UTC: rule + test pushed (3456fb07c): on_dialled asks every owed frame on the new conn; test a_reconnect_beside_a_dead_old_path_..., mutant fails it, 10/10 green under load. Next: evidence page reconnect-after-a-loss.md pushed before runs, then §12 cell NQR+NQM x5 on the emulator via a new workflow on this branch (harness from native-transport-arms-change).
2026-12-25 23:41 UTC: branch claude/reconnect-keeps-dead-wifi at e57be3345 (from native-first-version-phone-arm). Read: on Android the del_route reaches the client 0.1-2.5 ms before wlan0's del_addr, so still_assigned is true; emulated.py/first_version.py flush the address first. Next: rule in run.rs on_dialled (ask every owed frame on the new one), test Then::Lost, mutant, cell on emulator.
2026-12-25 23:39 UTC: claimed. Next: the brief.

## Result

Done. At Wi-Fi lost, Android removes the default route before wlan0's address (0.02–2.5 ms earlier, measured). switch-client then took the loss for Wi-Fi appearing and left the frame it had begun on the dead connection until the 30 s idle timeout. The namespace trials missed this because they flush the address first.
Fix (`claude/reconnect-keeps-dead-wifi`, draft PR 945 into `claude/native-first-version-phone-arm`): once the new connection opens, every owed frame is asked on it, and the old connection closes once its frames are whole on either connection. This removes code. The re-ask in `retire_old` is gone too; it would have ended a fill on the product server.
Test: the loss in the emulator's order. It fails before the fix, and its mutant fails it. The suite ran 10 times in a row, green.
Cell (`docs/native/evidence/reconnect-after-a-loss.md`, pre-registered `659a94330`, run 51867649904, emulator, 5 rounds): reconnect A median 0.14 s (0.14–0.19) against 23.85 s before; migration 0.08 s. All checks held. 1.006× bytes per byte needed at a loss. By its rule, B3 may run D1 on `099f0482b`; the phone plan's B3 now says so.
Cost when Wi-Fi only appears (derived, not run): up to one frame sent twice, 1.06×, and that frame no longer overlaps the next one. Nothing else to fix: the Wi-Fi-back cells will show it.
By reading: client/native redial.rs and the compose/flutter/rn cores ask every owed frame on the new session. The lean ring's carrier leaves the reconnect to the page.
Gate: lab,native green. Product part not run (no wasm-pack here). CI's gate did not run.
