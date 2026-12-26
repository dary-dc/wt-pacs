state: done
started: 2026-12-26 08:16 UTC
heartbeat: 2026-12-26 10:16 UTC
by: PXn3gYbD
outputs: claude/quiet-wifi-switch-client-redial, f43824f9d, PR 976

## Resume

2026-12-26 09:52 UTC: CI run 51921315210 polled again; next as before.
2026-12-26 09:23 UTC: CI run 51921315210 polled again (30 min); see its state; next as before.
2026-12-26 08:53 UTC: CI run 51921315210 still in The tries; waiting again (30 min poll). Then artifact redial-silent, by_case.py read, §10 results, ledger.py done.
2026-12-26 08:35 UTC: Line doc updated and within size (53da722b8+). CI run 51921315210 running the tries. Next: when done, gh api repos/dary-dc/wt-pacs/actions/runs/51921315210/artifacts, download redial-silent, python3 lab/reconnect-by-case/by_case.py read <dir>; §10 results; ledger.py done.
2026-12-26 08:24 UTC: Gate here stops at its prerequisite: client/transport/wasm/pkg missing, wasm-pack not installed in this container (not installed by the worker); switch-client tests 32 passed, comment budget passes. CI run 51921315210 in progress. Next: wait it (gh api .../actions/runs/51921315210), artifact redial-silent, by_case.py read, §10 results.
2026-12-26 08:24 UTC: Fix+test 388f7eb60; §10 pre-registered 2bef6b464; workflow 265ff8a09 run 51921315210 (silent, 15 rounds) in progress; draft PR 976 into claude/reconnect-move-by-case. Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/QUIET-WIFI-SWITCH-CLIENT-REDIAL/gate.log), then wait the run: gh api repos/dary-dc/wt-pacs/actions/runs/51921315210; download artifact redial-silent, python3 lab/reconnect-by-case/by_case.py read <dir>; results into §10.
2026-12-26 08:21 UTC: Fix and test pushed (388f7eb60, then budget trim): Closed of the current conn with frames owed -> change 'closed' -> re-dial in every mode; test a_fill_whose_connection_idles_out_unheard_redials_and_ends, both mutants fail. Next: quinn PTO read into evidence §10 with the pre-registered silent rerun; new workflow quiet-wifi-switch-client-redial.yml (Rust arms, silent, 15 rounds).
2026-12-26 08:18 UTC: Branch claude/quiet-wifi-switch-client-redial at e7ea56ac5 (from claude/reconnect-move-by-case). Next: plan (1) in lab/switch-client/src/run.rs — a current connection's close with frames owed re-dials under any trigger and mode; loopback test; quinn PTO read; then the silent cell rerun (Rust arms, 15 rounds) by CI.
2026-12-26 08:16 UTC: claimed. Next: the brief.

## Result

done. lab/switch-client: a close of the current connection with frames owed re-dials under any trigger and in every
mode (the native client's rule at the session's end); --idle-timeout-ms for the loopback test. Test
a_fill_whose_connection_idles_out_unheard_redials_and_ends fails today and with either part of the rule taken out;
switch-client suite 32 passed. Quinn's PTO backoff read: in a fill only the server probes, at P·(1,3,7,15,31,63…),
so for some round-trip estimates no probe falls between the drop's end and the idle close (theory, not checked).
Keep-alive (2): 2 lines but no help once the close comes, ~720 packets an hour per idle connection at 10 s; not built.
Rerun (§10 pre-registered 2bef6b464, CI run 51921315210, one Android 16 emulator, 20 Mbit/s, kind silent, 15 rounds):
0 of 43 counted Rust tries failed (§9: 6); six fills closed at 33 s, each re-dialled within 3 ms and ended done,
added wait 30.2 s. Voids 21 (start not on Wi-Fi in 90 s). The page arm still fails as in §9 (its own fix row).
Verdict: the fix merges; B3's D1 can run on it. Gate here stops at the WASM prerequisite (wasm-pack absent, not
installed); CI's gate did not run on a PR into this branch. Evidence: docs/native/evidence/reconnect-after-a-loss.md §10–§11.
