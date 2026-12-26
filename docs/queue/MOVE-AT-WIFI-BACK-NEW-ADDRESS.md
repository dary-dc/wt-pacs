state: done
started: 2026-12-26 15:57 UTC
heartbeat: 2026-12-26 16:19 UTC
by: RDgWHARh
outputs: claude/reconnect-move-by-case, 046bc96df, PR 968

## Resume

2026-12-26 16:17 UTC: results §4.1 pushed (046bc96df); next: scratch merge onto claude/reconnect-keeps-dead-wifi with the line-doc size step, gate --quick, PR 968 body, done
2026-12-26 16:16 UTC: rows of run 51972160170 pushed (d873cbc89); control shorter (7 of 8, -0.21 s), new address not decided (4 of 8 at <=-0.1 s, lower median -0.16 s); next: §4 results, design/recommendation lines in reconnect-after-a-loss.md §9, native line doc, PR 968 body
2026-12-26 16:02 UTC: protocol §4 pushed at b276fa45c (code, tests mutated); workflow at 7ece10d9b, run 51972160170 in progress; next: download artifact namespaces-wifi-back, commit rows to docs/native/evidence/move-after-an-outage/, read control first, write §4 results
2026-12-26 15:59 UTC: claimed 15:58; brief's own plan; next: theory and protocol as move-after-an-outage.md §4 on claude/reconnect-move-by-case (1cbe85068), then a new workflow (namespaces, cell appears, fill, §9's series at 20 Mbit/s, plain and masqueraded)
2026-12-26 15:57 UTC: claimed. Next: the brief.

## Result

Not decided at n = 8: with a new address the move is 0.11–0.16 s ahead of the reconnect at Wi-Fi's return in a fill (median, by lower median and midpoint), 4 of 8 pairs at -0.1 s or less, 6 needed (`move-after-an-outage.md` §4.1 on `claude/reconnect-move-by-case` at 046bc96df).
Protocol and theory pushed first (b276fa45c); run 51972160170, one GitHub ubuntu-24.04 runner, namespaces, cell appears, fill, 60 frames of 607 232 B at 20 Mbit/s, Wi-Fi 20 ms and cellular 40 ms each way, 8 rounds an address, seed 20261226; no try void or failed (32 of 32); busiest core at most 7 %.
Control (masqueraded to one address, from_previous): shorter, -0.215 s, 7 of 8: the rig stands for §9's case. The server's log shows 10.1.0.2 (new) and 10.9.1.1 (masqueraded) at every move.
Theory refuted: the new address costs more than one round trip; the new path sends 116–134 kB in its first 0.2 s against 418–444 kB kept (link 500 kB), pacing the only block; why quinn's pacer holds it is not derived.
No fix row: the product reconnects and does not move, so the slow new path costs the reader nothing today; it is part of the price of building the move.
reconnect-after-a-loss.md §9, docs/native/design.md's evidence line and the native line updated; PR 968's body updated. Lab code: emulated.py --rate-mbit and --fill-settle-ms, trace_read.py moves and the wait at Wi-Fi's return, tests mutated.
scripts/gate.sh did not run here (the WASM client's build tools are not installed in the container: gate.log); the touched lab tests pass. The line doc is within its size on the merge onto claude/reconnect-keeps-dead-wifi.
For the owner, in plain words: when Wi-Fi comes back mid-download, moving the connection was 0.2 s faster only because the server saw the same address. With a new address, which is what a phone gives, it is about 0.1 to 0.16 s faster and too uneven to call at eight tries. Reconnect first stands; the gain from moving is at most about a fifth of a second an hour.
Owner decision (optional): whether a 16-round rerun is worth deciding a gain that does not change "reconnect first".
