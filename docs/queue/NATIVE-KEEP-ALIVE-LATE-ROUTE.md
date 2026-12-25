state: done
started: 2026-12-24 23:53 UTC
heartbeat: 2026-12-25 00:06 UTC
by: PFqqrbJx
outputs: claude/native-keep-alive-late-route 19ad38453, PR 845

## Plan

Decided first (the brief's amendment): the knob or the simpler form. No source shows the route's timing is the cause (the review's M1: `emulated.py`'s `lost-0` adds the route via `cell` at once, and C0's fill died there in 38 of 40), so **the simpler form**, no knob on `emulate.sh`.
1. Correct `client-keep-alive.md`'s "Why C0 mostly lived" sentence in place (the netem emulation's route came back at once too; what differs is untested theory).
2. `emulated.py`: one `ARMS` entry `C0-ka` (C0 and `--keep-alive-ms 1500`); `round --arms` to run §1.6's three (default all, so no earlier cell changes).
3. The page `docs/native/evidence/client-keep-alive-netem.md`: the same three arms, 20 rounds, seeded order, the same table; pushed before the workflow file.
4. A workflow on this branch only (push-triggered, contents: read, pinned actions as `migration-arms-emulated.yml`), `lost-0 loss 0 fill` on a netem runner; rows committed from its artifact; `runs.tsv` by `keep_alive_rows.py` (extended to this layout if needed, tested, mutated).
5. Verdict by the table; on the first row: `C0-ka` joins N in `phone.py`, `phone_test.py` held and mutated, B3 and Sitting 3 corrected in place. Line doc, gate, draft PR into `claude/native-keep-alive-arm`.

## Resume

2026-12-25 00:04 UTC: 00:04 UTC: results pushed 19ad38453 (third row). Next: gate --quick, append the follow-up row (why C0 now moves) to the queue file, PR into claude/native-keep-alive-arm, done
2026-12-25 00:03 UTC: 00:03 UTC: run 51690059903 done; rows committed 9de80a20a. C0 done 20/20 (third row: nothing joins N). Next: §Results, migration-arms-emulated.md scoped, a row appended for why C0 now lives, line doc, gate, PR
2026-12-24 23:57 UTC: 23:57 UTC: workflow pushed b231eb140, CI run 51690059903 in progress (the counted run). Next: wait for it (gh api repos/dary-dc/wt-pacs/actions/runs/51690059903), download artifact client-keep-alive-netem into lab/switch-client/rows/2026-12-25-keep-alive-netem/ (drop pcaps), results, verdict
2026-12-24 23:56 UTC: 23:56 UTC: page pre-registered and pushed (1da9f5afc, 23:56); emulated.py C0-ka + round --arms; keep_alive_rows.py both layouts, test mutated. Next: .github/workflows/client-keep-alive-netem.yml push (the run), then rows from its artifact
2026-12-24 23:54 UTC: 23:54 UTC: chose the simpler form (no knob; plan in this file); sentence corrected 8091e8376 on claude/native-keep-alive-late-route. Next: emulated.py C0-ka + round --arms, keep_alive_rows.py on emulated layout, the page, then the workflow
2026-12-24 23:53 UTC: claimed. Next: the brief.

## Result

Done. The amendment's simpler form was taken: no source shows the route's timing is the cause, so no knob was added. `client-keep-alive.md`'s reason was corrected in place (`8091e8376`). `client-keep-alive-netem.md` was pre-registered at `1da9f5afc` and pushed before the workflow (`b231eb140`). It ran on emulated.py's lost-0 loss-0 fill, on one GitHub Linux runner with netem (CI run 51690059903), 20 rounds × C0, C0-ka and E-err in a seeded order.
Measured: C0 `done` in 20 of 20, C0-ka 20 of 20 (its keep-alive never fired: pings=4 as C0), E-err 20 of 20. In every run the client's first datagram from `cell` left 109–134 ms after Wi-Fi lost (a probe, theory). No core went above 8 %.
Verdict, as pre-registered: the third row. Nothing joins N, `--arms D1,E-os` stands, and phone.py is unchanged.
Found: `migration-arms-emulated.md`'s dead C0 fill (19 of 20 at `b76b09bcc`, same driver and cell) is not reproduced at `b231eb140`. Scoped in place there and in NM §5.3. The cause is untested (19 client commits and the server's BBR patch in between). Action today: NATIVE-C0-FILL-MOVES and its review appended (ledger `67480aa02`).
Code: `emulated.py` gains the `C0-ka` arm and `round --arms` (the default is the earlier four arms). `keep_alive_rows.py` reads both layouts. `keep_alive_rows_test.py` is in the gate and catches both mutants.
Gate: `--quick` stopped at prerequisites (no WASM build tools in the container). The touched steps were run by hand and pass. Three unresolved links and the personal paths in `rows/2026-12-24-keep-alive` were already at the base. All of it is in the gate log. Line doc 12 286 B.
Fixtures: emulation only (three namespaces, netem 20/40 ms, 50 Mbit/s, loss 0, the route back at once), quinn-proto 0.11.19 as patched, release builds, one runner. No time here is a phone's.
For the owner, in plain words: we reran the keep-alive test on the setup where the "do nothing" client used to freeze. With today's code it no longer freezes. It recovers by itself in about a quarter of a second, before a keep-alive would fire, so the phone test gains no keep-alive arm. The earlier "it freezes" result now needs explaining, and a follow-up row is queued to find which change fixed it. Until then the phone plan's skipping of those runs rests on an old result.
