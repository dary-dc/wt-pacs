state: done
started: 2026-12-25 23:39 UTC
heartbeat: 2026-12-26 01:19 UTC
by: sArHBazw
outputs: claude/ring-fewer-notices 433a54c8c, PR 940; runs 51866275263, 51868796163, 51869147039

## Resume

2026-12-26 01:02 UTC: counted run 51869147039 at 5f37b515c, android job since 00:42; next: read it (stamps.py, wakes.py), results + verdict, append the per-socket loss row
2026-12-26 00:32 UTC: setup 2 read and pushed de976df7b: rmem_max 256 KiB caps the fix; steps in every arm incl wt; counted run 51869147039 at 5f37b515c running; next: read it (stamps.py, wakes.py, read.py), results + verdict in carrier-ask-wait.md and ring-fewer-notices.md, append the per-socket loss row
2026-12-26 00:12 UTC: fix pushed 5f37b515c (endpoint with 1 MiB SO_RCVBUF), counted run queued behind setup 2 (51868796163, counts drops); next: read setup 2 drops, then the counted run with stamps.py and wakes.py, write results+verdict in both pages
2026-12-26 00:09 UTC: setup 1 (51866275263) read: wait is first-byte→whole in ~30 ms steps (PTO), hypothesis receive-buffer drops; setup 2 at f4e4b720f counts RcvbufErrors; next: fix = native-client endpoint with Chromium's 1 MiB SO_RCVBUF, used by carrier and relay, then counted rerun
2026-12-25 23:46 UTC: stamps pushed at 2670fd05b (doc 64dfd1e25); setup run of ring-fewer-notices.yml on that push; next: read its visits with lab/link-total-cost/stamps.py OUT, name the hop, fix, counted rerun
2026-12-25 23:39 UTC: claimed. Next: the brief.

## Result

Done: the second outcome. `docs/native/evidence/carrier-ask-wait.md` (pre-registered 64dfd1e25, predictions with the change 5f37b515c), every hop of a frame asked alone stamped (shell, carrier, page; `lab/link-total-cost/stamps.py`, tests mutated).
Fixtures: one ubuntu-24.04 runner, android-36 x86_64 emulator, WebView 162, `dbts_a1`; setup runs 51866275263 and 51868796163, counted rerun 51869147039 (five arms, five rounds, 1 GiB, 50 visits, no miss, 600 carrier asks stamped, each sum its wait). Ratios on one runner, no time a phone's.
Measured: the carrier's hand-overs are each under 1 ms (the post back 2.8 ms on the port: C4 in, small); C1 (UI-thread delivery) and C2 (`block_on`) out. The wait is the frame's bytes arriving at the Rust QUIC client (5→6, 17–28 ms decode off), in ~30 ms steps; the relay behind `ws` steps as often (46 of 100 asks over 25 ms against 44–55), Chromium's client 5 of 100.
Change: one client endpoint with Chromium's 1 MiB receive buffer (native-client, carrier, relay); capped at 256 KiB on this emulator, it did not remove the steps (Q1, Q2 refuted). Journal still later than `ws` (24.2 against bound 11.8 decode off; 32.3 against 23.7 on), processor 0.51 / 0.83 × `ws`: `ring-fewer-notices.md` rerun added, its verdict corrected in place (the wait is not the carrier's), still provisional.
Action: ASKED-FRAME-STEPS and its review appended (the loss counted per ask at both ends, then the change).
Not run here: the full gate (the container lacks wasm-pack; installing is not allowed; gate log on the ledger); cargo tests (native-client, carrier), the Python tests, comment budget and the line-doc size on the merged tree are green; CI's three jobs green on every push.
In plain words: the app's own plumbing is not what makes a lone frame late; the network code receiving its bytes is, in ~30 ms steps, behind the local socket too. A bigger receive buffer did not help on this test phone, which caps it. The next row finds where the bytes are lost.
