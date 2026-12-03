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
* Odd, for the reader (no verdict): G-scroll's groups of 1 at 25 frames a second wait a median 431-555 ms against
  24-69 for groups of 8; G-scroll's g8 forward 25 fps median (69 ms) is well above K's and T's (16-22). E: the exact
  series alone filled in 1127 ms against the view's 1601.
* Desktop: not run.
