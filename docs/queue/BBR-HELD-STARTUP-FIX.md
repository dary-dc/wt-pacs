state: done
started: 2026-12-31 18:30 UTC
heartbeat: 2026-12-31 18:47 UTC
by: 4VN8eBu4
outputs: claude/bbr-held-startup 45f830f3bc, PR #1107 (draft into claude/release-v0); rows docs/queue/BBR-HELD-STARTUP-FIX/ (f08ffd5bb7)

## Resume

2026-12-31 18:46 UTC: 2026-12-31 18:46 UTC: draft PR #1107, line doc (45f830f3bc); server tests running by hand (gate stops at the WASM prerequisite); next: their result into gate.log, ledger.py done
2026-12-31 18:44 UTC: 2026-12-31 18:44 UTC: evidence + design line pushed (a371186ff2); the review's note (B1) agrees with the model rows: c725 never held in Startup; no new fix row (LIST-LIMIT-AND-CONTROLLER-FIX (5) re-points). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/BBR-HELD-STARTUP-FIX/gate.log, draft PR, line doc, done
2026-12-31 18:43 UTC: 2026-12-31 18:43 UTC: model rows pushed (f08ffd5bb7): patch moves 2 of 416 rows, none worse (spread 0, deterministic); c725 2 MiB was never held Startup in the model: ProbeBw, window grows by ack height. Next: evidence file + design.md line, gate, draft PR, fix row for ProbeBw growth, line doc, done
2026-12-31 18:38 UTC: 2026-12-31 18:38 UTC: ab.sh pushed to the ledger (e1b400ad62); running it: docs/queue/BBR-HELD-STARTUP-FIX/ab.sh > rows.tsv; next: compare arms, evidence file, line doc, draft PR
2026-12-31 18:37 UTC: 2026-12-31 18:37 UTC: test pushed (c8250ebc10): passes 14/14 patched, fails 5/5 with the patch left out of WHAT; next: wsim.rs rerun patched vs unpatched, interleaved, seven links (docs/queue/LIST-LIMIT-AND-CONTROLLER/run.sh)
2026-12-31 18:32 UTC: 2026-12-31 18:32 UTC: patch pushed on claude/bbr-held-startup (6d556da616); next: server test (W 64 KiB under BBR's 240 kB initial window, loopback, cwnd must stay), mutate, then wsim rerun
2026-12-31 18:30 UTC: claimed. Next: the brief.

## Result

Patch `patches/quinn-proto-0.11.19-startup-app-limited.patch` on `claude/bbr-held-startup` (draft PR into `claude/release-v0`): quinn's BBR grows Startup's window only on acknowledgements not application-limited (RFC 9002 §7.8, quoted in the evidence); nothing else of BBR changes. Evidence `docs/transport/evidence/bbr-held-startup.md`, one Decided line in `docs/transport/design.md`.
Test `bbr_held_in_startup_by_the_send_window_grows_no_window` (server, loopback, W 64 KiB under a 4 MiB initial window, initial RTT 1 ms): window stays 4 194 304 B after 16 MiB, 14 of 14 runs; with the patch left out of `patch_crate.sh` 23.2–23.3 MB, 5 of 5 fail (measured, one container, debug build). Held Startup is real on quinn's stack when W binds from the first round.
Model (`wsim.rs`, crates.io 0.11.19 as published vs patched, seeded order p u u p, 8 links, 416 rows an arm): deterministic, spread 0, arm u reproduces the published rows; the patch moves 2 of 416 rows (slow-deep second session, 2 MiB: window peak 5 431 → 3 307 kB), none worse. Rows `docs/queue/BBR-HELD-STARTUP-FIX/` (f08ffd5bb7).
The brief's premise does not hold in the model, as the review's note (B1) says: at c725 2 MiB BBR is out of Startup by 0.75 s and its window grows ~6.4 MB/s in ProbeBw through max_ack_height (its bandwidth estimate half the link's), flag set; the same growth appeared on loopback in runs that left Startup. "Held Startup gone at c725 2 MiB" is moot: it was never there. Not fixed here: LIST-LIMIT-AND-CONTROLLER-FIX item 5 re-points this mechanism; one exploratory run of the same rule on ProbeBw is in the rows (windows 63 → 5 MB at c725, but 99 of 320 BBR rows move both ways, loss up to +0.22, queue up to +931 ms in one quiet phase): not free.
Gate: `scripts/gate.sh` stops at its prerequisites here (the WASM client unbuilt: no wasm32 target or wasm-pack, not installed); the touched steps by hand, green (comment budget, links, patch checks, series-server tests with and without telemetry): `docs/queue/BBR-HELD-STARTUP-FIX/gate.log` (0ebc2f1e74). CI runs on PR #1107.
For the owner: our BBR had a rule that let its window grow forever in its first phase when the list's own limit held the sender back. The patch stops that, and a test on the real stack fails without it. But on the links we modelled BBR had already left that phase, and its window grows for a second reason (it thinks acknowledgements come early); the patch does not touch that, and stopping it is a separate, queued question that needs measuring first.
