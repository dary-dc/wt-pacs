state: done
started: 2026-12-22 03:05 UTC
heartbeat: 2026-12-22 03:08 UTC
by: iYnGSkV4
outputs: findings docs/queue/EMULATOR-PILOT-FIX-REVIEW/findings.md (d0a097759); PR 617 ready to merge at 183f9c832, not merged

## Resume

2026-12-22 03:06 UTC: reviewing PR 617 at 183f9c832 (worktree /tmp/rev); next: run times vs pre-reg commit, artifact of run 50956507934 vs rows, recompute, tests+mutants; findings to docs/queue/EMULATOR-PILOT-FIX-REVIEW/findings.md
2026-12-22 03:05 UTC: claimed. Next: the brief.

## Result

No blocker; ready to merge: `claude/emulator-pilot`, `183f9c832` (into `claude/lab-tools` under the merge rules; this row merges nothing). Blind review of PR 617: `docs/queue/EMULATOR-PILOT-FIX-REVIEW/findings.md` (d0a097759).
Holds: the re-check was pre-registered at 3b1bd42ab (02:09) before its first run (02:10); its protocol is unchanged up to the counted run (96af735fa). The committed rows are byte-equal to run 50956507934's artifact (server.log equal once its colour codes are stripped). Recomputed: 10/10 died going to mobile, 10/10 kept at the return; 397 readings, all with `mobile_data_always_on` 1 and cellular id 101; 20 sessions, all from loopback. Every fix-brief item is done. Tests pass 9+5+18; 8 mutants killed; budget ok; links unchanged (3).
m1: the page numbers the re-check's runs 13 to 16, but GitHub numbers them #15 to #18; #13 and #14 (cancelled) are unlisted. Commits and ids still trace them.
m2: the window's times mix the emulator's clock with the runner's (0.51 s apart, per clocks.txt). Corrected: 4.1 to 6.3 s and 39.6 to 40.3 s. No outcome changes.
m3: browser and pace are ruled out by measurement. That always-on cellular causes the `kept` is derived only: no arm ran with the setting at 0. It should be labelled so, and that arm named in the scope.
n1: the diagnosis load silently did not run (`console.jsonl` empty).
Downstream: EMULATOR-SWITCH-ORDER ends "not run" as pre-registered. LOCAL-LINK-ANDROID-EMULATOR may run (Chrome 133 or Chromium 162).
Not run here: scripts/gate.sh (WASM prerequisite missing in the container; only lab Python and docs changed).
Fixtures: one ubuntu-24.04 runner, android-36 x86_64, Chromium snapshot r1779747 (not Google Chrome), slirp NAT, 10 rounds; no time quoted as a phone's.
For the owner, in plain words: the re-check was done properly and its numbers match the raw files. A newer browser and the phone's slower pace both changed nothing. The emulator still keeps the connection through Wi-Fi's return, where your phone dropped it, so it cannot stand in for the phone at a network switch. The likely reason is that the emulator keeps mobile data on beside Wi-Fi, but that is inferred, not tested. If your phone turns out to have "mobile data always active" off, one more emulator run with it off could change this.
