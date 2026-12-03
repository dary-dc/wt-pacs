state: started
started: 2026-12-02 23:45 UTC
heartbeat: 2026-12-03 02:00 UTC
by: local coordinator; the run by a local run session
outputs: claude/device-round-3 090cbdd90 (docs/phone-rows/raw/round-3-release/phone.jsonl, phone-read.txt)
## Resume
The phone part is done and pushed; the desktop part has not run. To finish, on this laptop, from the worktree
/home/dardev/Desktop/projects/wt-pacs-round3 (claude/device-round-3, 090cbdd90; measured code a7bad102b5, rows dir
suffix 75b8e7e643):

1. `lab/devices/release_round.sh desktop` (about 35 min). Screen unlocked, the Chrome window visible, the machine
   otherwise idle: no builds, containers or other Chrome runs from any session. It has no Enter prompt. Never yet
   run on the Flatpak Chrome: expect a tooling fix in the first minutes (harness only, committed and tested).
   target/round-3/desktop-75b8e7e643/rows.jsonl holds only its start row (stopped by Ctrl-C before any open); the
   same command goes on from there, 60 of 60 pairs to run.
2. `lab/devices/release_round.sh read`: prints both devices' reads and copies the stripped rows to
   docs/phone-rows/raw/round-3-release/ (phone.jsonl is rewritten with the same rows).
3. Check desktop.jsonl and desktop-read.txt for no address, serial, host name or home path; commit them to
   claude/device-round-3, push; set this row to done with the commit and one line a cell.

If the phone part is ever rerun non-interactively: something in its setup reads stdin, so a newline piped in is
lost and its Enter prompt reads end-of-file. Feed the newline only after the prompt's text is printed.
## Result
* Phone: 60 of 60 pairs and 4 warm-up opens in 41 min, 0 failed opens, no retries; the WebSocket cell ran (the
  certificate warning was answered). The phone's stay_on was 0 before and after. Rows checked: no serial, address,
  Wi-Fi name, host or home path.
* Desktop: not run.
## The phone, read by the rules written before it (measured; medians, 12 pairs)
* K, the cache: works by its rule. A reopen takes its window's 16 frames from the cache and none from the wire; its first
  picture 896 against 1 055 ms (x0.86 [0.75, 0.96], *not decided* against the tenth that matters). *Lossless* a second time 80
  against 212 ms.
* G, groups of 1 against 8: jumps earlier (189 against 512 ms, 164 against 407, 142 against 206), but the 25-a-second scroll
  is worse, so **not the candidate by the rule**; the cause looks like our decode queue (row SCROLL-BACKLOG), to be run again after it.
* T: the WebSocket ties WebTransport on first picture and on the scroll's median waits; its fill is not decided.
* E: the exact series alone fills its window in 1 127 against 1 601 ms (x0.68) and scrolls back at 25 a second with nothing
  skipped, against 21 of 49: on this link the phone's decoder binds, and the exact frame is the cheaper one to decode.
* Limits: one phone, one home Wi-Fi link at an 866 Mbit/s link rate, one DBT series, no ultrasound; first picture and fill
  differences under about a fifth cannot be decided at this size; 9.4 slices a second not run.
