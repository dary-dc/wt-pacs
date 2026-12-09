state: done
started: 2026-12-09 00:31 UTC
heartbeat: 2026-12-09 00:51 UTC
by: yiw5Rzu4
outputs: claude/work-ledger 6bdd96c50 (docs/phone-rows/run-card-2026-12.md §The cellular sitting, its sittings row, §Not in this round amended in place); claude/phone-host-cells 27a6aaf03 (7443966cc: claude/release-v0 4c07d34da with claude/device-round-mobile d4a2bc21d merged, docs/lines/client.md kept the release's; 5c98c4978: docs/phone-rows/raw/survival-loopback-2026-12-09/; 27a6aaf03: docs/lines/client.md §Owed runs); PHONE-HOST-CELLS-REVIEW appended to docs/queue-2026-12-05.md. No PR (none named), nothing merged.
## Resume
Done. Nothing owed by this row; its review is PHONE-HOST-CELLS-REVIEW.
## Result
* **The card section** lays out the cellular sitting in the brief's order: (1) the mobile round's T, D (6 pairs each), then J;
  (2) survival H1, H2 and the migration cell; (3) O, O-press, L, I, H3 as time and data allow; S, W and L-doze left out. Steps
  b to e about 2 h 50 min, f about 2 h 40 min more (*derived*, upper bounds); data at most about 4.3 GB (*derived*, the sum of
  each cell's own figures, each a whole fill an open), within the owner's ~4 GB word with no cut. Host only as `$HOST`; no
  runner job from step a to the end (the jobs' head printed at both ends).
* **Found, fixed in the card's step a**: both kit drivers mirror `dbts_b1-level` from the host and refuse without it; the host
  serves only dbts_b1-q8-g8, dbts_b1, usb_cine (HOST-FIRST-RUN). Step a copies it from the laptop's set and restarts the host's
  server (*theory*: not run; the owner's SSH).
* **Found, changed**: the kit's branch serves its own client, the release of 12-03. `claude/phone-host-cells` merges the kit onto
  `claude/release-v0` (no file of client/ or server/ changed), so the phone measures V0. **Measured** on loopback (one run each,
  headless Chrome 158, synthetic 82 MB series, 8 Mbit/s relay): H1 noticed 3 055 ms, 0 withheld; O at 60 s **0 withheld, the fill
  completed**, where the 12-07 client withheld 40: survival's O prediction is the old client's (`c4737b49c` removed #lostOnce).
* Not checked: the mobile round's dry run (needs the demo series, absent here): step b's first pair is its check, with a fallback
  named. The gate stopped at its prerequisites (the WASM client not built here); survival_test.py, release_round_test.py and the
  comment budget pass on the branch.
* Fixtures and limits: one cloud container (4 cores), headless Chrome 158 on SwiftShader, one synthetic series, one run a cell; no
  phone, no host, no mobile network touched. The migration cell's commands as its §5 registers them, from its own branch.

**For the owner, in plain words**: the next phone sitting is the one only your phone's SIM can do: the phone talks to your lab
host over the mobile network, and we learn whether the WebSocket or WebTransport is the better carrier there and which delivery
fills first (T6, T11), what happens when the phone hops between Wi-Fi and mobile data, and whether Chrome can move a live session
between networks. The card now has every command, in order of value, about 3 h for the important part and 2.5 h more if you
want the rest, about 4 GB of data at most. Two things had to change before it can run: your host lacks one of the three DBT
series the tools ask for (step a copies it over, a few minutes of your SSH), and the tools would have tested an old copy of the
viewer, so they now run on the V0 release. A first check on the cloud already shows V0 keeps every slice through a one-minute
outage where the older viewer lost 40. Nothing to decide.
