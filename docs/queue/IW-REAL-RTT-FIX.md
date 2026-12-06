state: done
started: 2026-12-06 13:41 UTC
heartbeat: 2026-12-06 13:54 UTC
by: r2yWZNtE
outputs: claude/cell-profiles 758b1873b (7864593c5 correction in place, ce18bf850 phase cell and protocol pre-registered, ebae210f6 raw rows, 758b1873b results, verdict, design.md and docs/lines/codecs.md); no PR (the row names none); nothing merged
## Resume
Done. Next is IW-REAL-RTT-FIX-REVIEW (a session that wrote none of it).
## Result

1. **Corrected in place** (`docs/transport/evidence/initial-window-real-rtt.md`, `7864593c5`): B1 (the `lte-trace` push "+22 %" is the trace's
   phase; "it does not pay" withdrawn), M1 (one fixed loss draw, `--seed 1`), N1 (the protocol's stamp 11:28, not 11:50); `design.md`'s line.
2. **Lab, each a no-op at its default** (`ce18bf850`): `link_impair.py --trace-offset-ms`; the `first_ask` client prints `session_ms` (connect to
   the ask's last byte); `first_ask_cells.sh phase`; `first_ask_summary.py <rows> [FIELD]`. Checked: one `forms` round gives the same row fields
   and readings in the first run's spread; `cargo test -p window-harness` ok; comment budget, links, personal paths ok.
3. **Rerun, pre-registered** (`ce18bf850`, before the rows `ebae210f6`): push 12 000 against push 38 400 on `lte-trace`, 24 rounds a size, round i
   at trace offset (2i+1) x 140 s / 48 and loss seed 2000+i, both arms of a round sharing them, AB/BA. *Measured*, 38 400 - 12 000:
   250 kB ask **+0.1 ms [-5.5, +2.9], 10/22**; session **-11.6 [-27.1, -1.5], 16/22**. 50 kB ask **-1.2 [-9.1, +5.1], 12/23**; session
   **-24.0 [-39.8, -15.0], -3 %, 19/23**. All inside the predictions. Phase spreads the 250 kB ask 153-2 276 ms in both arms alike.
   At 250 kB 38 400 loses more (3.13 against 1.30 a session), not explained (no qlog); loss-free pairs read the same.
4. **Verdict**: B1 holds. With the opening ask, the window costs nothing measured on the trace form and saves 1-3 % of the session;
   the default stays 12 000 B for a small gain, not a cost. Scope: `lte-trace` only (one recording, 24 phases, 24 seeds a size),
   random 50/250 kB frames, one 4-core cloud container, the quinn `first_ask` client, no browser, no phone, no real link.
5. Gate: `scripts/gate.sh --quick --no-browser` stops at its prerequisites (no `wasm-pack` here, the WASM client unbuilt); the steps that
   touch this change were run by hand (above). Nothing of the product changed.

For the owner, in plain words. The earlier run said a bigger first burst made the first request after opening 47 ms slower on the
recorded LTE drive. The review showed that this came from replaying the recording from its start on every run, so the slow moment
always fell at the same instant. I added a way to start the recording anywhere and ran 24 starting points across its 140 seconds,
each with a different loss pattern, both burst sizes meeting the same point. The request then takes the same time with either burst
(where in the recording you are changes it from 0.15 s to 2.3 s, the burst size not at all), and the whole session ends 12 to 24 ms
sooner with the bigger burst. So there is no cost to withdraw the default for, and not enough gain to make it worth changing now.
