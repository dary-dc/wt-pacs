state: done
started: 2026-12-06 06:41 UTC
heartbeat: 2026-12-06 07:29 UTC
by: NGDSFg5Y
outputs: claude/exact-race-run 3aa0d7bcc (fix 5db00ab6b; README §The re-dial and rows c4feb9582; line doc 3aa0d7bcc); no PR (lab)
## Resume

Done 2026-12-06 07:29 UTC. Nothing left; EXACT-RACE-C-REDIAL-REVIEW appended (blind), and EXACT-RACE-LOSS's needs are met.

## Result

Fixtures and limits: `dbts_b1` (50 frames, 2560 x 3328, 10 of 16 bits) and its view at Q 8 G 1; one 4-core cloud container,
headless Chromium, the userspace link; arm `Cpause`, one round per link (a load during, a load at rest, two presses each); no
phone, no A in these rows, no 103 Mbit/s loss cell.
- Reproduced first (*measured*): the 1 % loss round failed both C loads; a loopback forced re-dial already survived.
- Diagnosed from the page's log (*measured*; instrumentation not committed), three lab faults, none C's: (1) the exact chunks
  never moved the owner's last-byte time, so the view's asks waiting behind the ranked exact stream saw 3 s of silence and the
  view re-dialled the one session mid-frame (cut at 1 159 400 of 2 189 112 B); (2) the cut stream reached the guest as a clean
  end, read as *truncated*, a loss the downloader never asks again; (3) the relay's idle exact backend timed out at 30 s and
  closed the browser's session.
- Fixed in `5db00ab6b` (lab only, product untouched); `run.mjs` gains `--freeze MS` (a forced re-dial) and `--relay-log`.
- Shown (*measured*, every exact frame exact, no page error): loopback `--freeze 4000`, press 1 4238 / 4145 ms (the freeze),
  press 2 339 / 129; 18 Mbit/s 46 ms 20 ms 1 % loss, presses 6149 to 6948 ms, no re-dial needed. Rows
  `lab/exact-race/rows/redial-*-1206.*`; README §The re-dial; the race's old mechanism corrected in place.
- `scripts/gate.sh --quick` green at `3aa0d7bcc` (skipped by name: native painter and window, stacks end to end, cross-codec
  arm and Firefox, nginx, the decoders' rebuild and absence checks).

In plain words, for the owner: the test version of "one line for both" broke on a lossy link for three reasons of its own. It
took the lossless frame's traffic for silence on the view and reconnected in the middle of it; after a reconnection it treated
the half-received frame as broken for good instead of asking again; and the test relay let its quiet line to the lossless server
time out after 30 s, closing everything. With those fixed, a forced reconnection and a lossy link both delivered every lossless
frame. On the lossy link each press took 6 to 7 s in this one round. Whether that is better or worse than today's design is
for the next row (EXACT-RACE-LOSS) to measure fairly. No owner decision.
