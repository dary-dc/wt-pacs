state: done
started: 2026-12-24 22:30 UTC
heartbeat: 2026-12-24 22:51 UTC
by: 2b6DEusP
outputs: claude/native-keep-alive-arm 311508523, PR 834

## Resume

2026-12-24 22:46 UTC: 311508523 line doc; ledger 39adec4a0 B3 + Sitting 3. Running gate --quick --no-browser --parts lab,native --brief --log /tmp/wt-ledger/docs/queue/NATIVE-KEEP-ALIVE-ARM-FIX/gate.log. Next: append late-route row + review, PR 834 body, done
2026-12-24 22:45 UTC: 49143ab39: rows + results + verdict (row 3: C0 died 4/20, E-os-ka leaves Sitting 3). 0d00361af m1-m3. Next: §5.3 corrected (M1 + arms), ledger PHONE-PLAN-NATIVE B3 + PHONE-SHORT-SITTING Sitting 3, append late-route row, line doc, gate, PR 834 body
2026-12-24 22:35 UTC: fdb7bcf47: page pre-registered + keep_alive_cell.sh. Running: lab/switch-client/keep_alive_cell.sh lab/switch-client/rows/2026-12-24-keep-alive 20 20261224 (debug builds in target/debug; iproute2 via apt). Next: rows committed, results in the page, §5.3 corrected, arm chosen
2026-12-24 22:34 UTC: claimed; building switch-client, series-server, pack-series (debug); iproute2 installed. Next: page docs/native/evidence/client-keep-alive.md pushed before the run, then 20 seeded rounds of C0, C0-ka, E-err fills on emulate.sh
2026-12-24 22:30 UTC: claimed. Next: the brief.

## Result

Done. `claude/native-keep-alive-arm` `311508523`, draft PR 834 updated (body); ledger `39adec4a0`, `7abd20d2f`.
M1: `native-migration.md` §5.3 corrected in place. quinn arms the keep-alive only on a packet received and fires one PING, so it bounds nothing on the new path (*source*). The old sentence is kept as *Was*.
M2: §1.6's cell was pre-registered in `docs/native/evidence/client-keep-alive.md` at `fdb7bcf47` before the first counted run. It ran 20 seeded rounds × C0, C0-ka (1500 ms), E-err: a fill at Wi-Fi lost on `emulate.sh`, rows in `lab/switch-client/rows/2026-12-24-keep-alive/` (*measured*). `done`: C0 16/20, C0-ka 20/20, E-err 20/20.
C0 lived because the route comes back inside quinn's ACK delay (*theory*). So the pre-registered third row applies: no arm is chosen, `E-os-ka` leaves Sitting 3, and the command is `--arms D1,E-os` (2.4 GB, about 95 min). PHONE-PLAN-NATIVE B3 and its totals (10.2 GB with R) and PHONE-SHORT-SITTING §Sitting 3 are corrected in place.
Read after the run: in the 4 C0-ka runs its own traffic did not move, the keep-alive moved it at 1.50–1.51 s, and every C0 not moved by itself died. Appended: NATIVE-KEEP-ALIVE-LATE-ROUTE (route back after the ACK delay) and its review.
m1–m3 fixed: the test doc comment, the fake adb's `replace`, the check's message. The m2 race is not reproduced in 10 runs, but this is not proof (the race was 2 in 20). There is no new assertion to mutate.
Fixtures and limits: one 4-core cloud container, no netem, debug builds, a synthetic 64 × 256 KiB series; behaviour only, no phone time. Gate `--quick --no-browser --parts lab,native` OK in 219 s; 31 switch-client tests pass. Line doc 12 261 B.
For the owner: we tested whether a 1.5 s "still here" ping lets a connection that does nothing on a network change recover a download when Wi-Fi drops. In our emulation the connection usually recovered without it, so the test could not decide. The phone run therefore keeps two ways (reconnect, move), which saves 1.2 GB. In the few cases where only the ping could save it, it did, every time. A follow-up emulation that makes every case like that is queued.
