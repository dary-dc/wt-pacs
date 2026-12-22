state: done
started: 2026-12-22 21:14 UTC
heartbeat: 2026-12-22 21:26 UTC
by: 9YTHSXUg
outputs: claude/disk-readers ead8c7e55, PR 648

## Resume

2026-12-22 21:20 UTC: Pushed ba408e6ef (code + page); synthetic checks on ledger docs/queue/DISK-READERS-PLAN-FIX/. Next: --quick smoke (scratchpad), mutate summary checks, gate --quick, codecs line doc, PR 648 body, done.
2026-12-22 21:18 UTC: Pushed code fixes (summary.py B1/M1/M2/M5, run.sh M3/M5/m3, server_ab client CPU, onto test mutated). Next: synthetic-row checks of summary.py, --quick smoke, page edits (M1-M4, m1-m3), gate, line doc.
2026-12-22 21:14 UTC: Claimed; on claude/disk-readers b178be614. Next: B1 summary.py, M1 A1aa, M2 utilisation, M3 asks, M4/m1-m3 page, M5 test+named. Then checks, gate --quick, line doc, PR 648.
2026-12-22 21:14 UTC: claimed. Next: the brief.

## Result

Done 12-22. On `claude/disk-readers` `ead8c7e55`, PR 648 (draft, body updated). B1, M1–M5 and m1–m3 are closed as the findings file states them.
B1: the cold floor covers only arms that warm nothing ahead. An A2 row counts where its cell's A1 row was cold. The miss share is a result column, and there is a fill line for prediction 4.
M1: the pool A/A is `A1aa`, and each contrast takes its own path's A/A (the larger where it crosses paths). M2: server and client use per row, with `SATURATED` at ≥ 0.9 and no wait contrast judged there. The client's CPU is its own schedstat on stderr, not getrusage: same source as the server's, and other scripts' columns are untouched.
M3: ≥ 256 waits a cell and 6 rounds. M4: the NVMe threads are ~64 (D), and the read size of the 840 MB/s row is unstated. M5: a new test, mutated and it fails; `named` checked in run.sh and summary.py.
Checked: synthetic rows that fail B1, M1, M2 and M5 under the old summary and pass under the new one; one `--quick` smoke, untimed (every row cold, each arm on its path, named ≤ slots). Fixture: one 4-vCPU cloud container.
Gate: `--quick` stops at its prerequisites (no wasm-pack), so the runnable steps were run by hand and passed. 3 doc links are unresolved, as on `claude/release-v0`. Files: `docs/queue/DISK-READERS-PLAN-FIX/`.
Also fixed: the codecs line doc was over its 12 288 bytes on this branch; it is now one entry.
In plain words: the scoring script now keeps the rows where "tell the kernel what is coming" works, and it keeps every fill row. It can tell when the test machine is the limit. Each reader gets enough samples at light load, and a lever that never reached the reader now shows up.
Owner: the past-RAM run now needs a ~100 GiB series on a 16 GiB-RAM host (was ~60 GiB), because 6 rounds, 256 waits a cell and a seventh arm each add to it.
