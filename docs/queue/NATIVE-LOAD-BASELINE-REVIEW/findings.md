# Review of `claude/native-load-baseline` at `3f569f04e` (draft PR 755): `docs/server/evidence/load-by-transport.md`

Blind: this session wrote none of the page, its advocates' amendment or the arms' code. Read 2026-12-23 against the
brief (`docs/queue-measure-2026-12-22.md` §NATIVE-LOAD-BASELINE), the queue file's rules and `CLAUDE.md`.

**Verdict: no blocker. Ready to merge: `claude/native-load-baseline`, `3f569f04e`** (the brief says not merged here).

## What was checked, and how

* **Pushed before any counted row:** yes. The page has no rows. Its protocol commit `16bb20e46` differs from the tip
  only by one row name dropped (`git diff 16bb20e46 3f569f04e`). Nothing has run.
* **The brief's four points:** (1) one table, each row with its fixtures; (2) the costs, kernel socket memory
  included; (3) the point that the native client meets the same server code; (4) the run: three arms, N 1/16/64, four
  links, a Williams order, advocates, saturation. All four are present.
* **The same server code, checked in the source:** `server.rs:292–298` adds `wt-pacs/1` to the same rustls config. One
  `quinn::ServerConfig`, from `config.tuning.to_transport_config()`, serves both ALPNs on one endpoint. §1's
  inheritance claim holds as theory.
* **quinn's source, read from crates.io's quinn-proto 0.11.19 and quinn 0.11.11** (the versions in `Cargo.lock`):
  * `spaces.rs:651` sets `ack_eliciting_threshold: 1`, and `:662` changes it only on ACK_FREQUENCY.
  * `transport_parameters.rs:174`: quinn always advertises `min_ack_delay`, so a native client would accept the
    server's request. A1's "the lever is the server's" holds.
  * `config/transport.rs:248`: `ack_frequency_config` defaults to `None`.
  * `config/transport.rs:376`: `max_idle_timeout` is 30 000 ms. This is the 30 s that `docs/defaults.md` marks
    "quinn's source not read".
  * quinn `connection.rs:407–411`: the `wait_idle` text, as quoted.
* **Figures recomputed from their pages:**
  * `transport-waste.md` §6: 4.1–5.3 ×; 0.81–0.83 and 3.34–3.53 ms a MB; 16.1, 12.0 and 3.7 MiB after its 12-22
    correction; 71.4 datagrams received; one ACK per 9.4–9.8; 701 datagrams; 149 and 27 syscalls; 54.4–60.4 and 23.
  * `tcp-controllers.md` §10: 41.0 MB, 34.3 MB, 0.8 MB, 2.27, 1.06, 14.51, 14.80 and 91.90 s, 70–180 and 165–1 100 ms.
    41.0 ÷ 34.3 = 1.20 and 91.90 ÷ 14.80 = 6.21 (*derived*).
  * `sent-bytes.md` §9 `c150`: WS 1.07, WT 2.11. `host-ceiling.md`: 46.85 and 52.95. `docs/WIRE.md:423`: as quoted.
  * `admission.md`: Chromium 141, about 30 s. `docs/defaults.md`: 256 and 16.
  * The series' 107 407 602 B. 701 ÷ 2 = 350.5 and 350 ÷ 71 = 4.9 (*derived*).
  * All match, except m1.
* **Each arm at its best:**
  * WS-lowat is the setting every earlier WS bytes row used.
  * WS-retries is used for the dying cells.
  * WT-bound, NQ-bound, the lean copies and NQ-ackfreq are present.
  * No arm runs below a setting that an earlier page found better.
* **Docs rules:**
  * No row name in `docs/` (grep).
  * `docs/lines/native.md` is 10 715 B, under 12 288. `claude/release-v0` is an ancestor, so no merge is needed.
  * `scripts/check_links.py`: 3 unresolved, the same 3 as on `claude/release-v0` `987a442d2`, so none is new.
  * Comment budget: ok.
  * No CI check ran on `3f569f04e`. The change is docs only.

## Minors (none blocks; m3, m4 and m6 are for NATIVE-LOAD-RUN's pre-count amendment)

* **m1.** In §2, "peak RSS rise a session, view and exact: 5.24–10.49 MB" is wrong. `session-cost.md` §Results' 25
  CLEAN and CR rows give **5.24–12.04 MB**: 11.32 on CLEAN `dbts_b1` B, for example.
* **m2.** A1 says WS-lowat's `tcp_notsent_lowat` 16384 is what `run.mjs:128` "sets for every earlier WS row". That is
  true of the bytes rows (`sent-bytes`, `tcp-controllers`, `exact-frames-under-loss`, `fast-link`). It is not true of
  `transport-waste.md` §6's loopback WS rows: `lab/transport-waste/run.mjs` sets no sysctl. §2's WS CPU, RSS and
  `writev` figures therefore have no lowat set.
* **m3.** The **police** link is not yet a fixture. The measured `c40-police` is the relay's 10 ms tail-drop queue of
  25 000 B, called a policer by the derivation in `tcp-controllers.md` §4 (lines 76–78). It has never run on the
  kernel link. Before any counted row, the run should state which of these it uses: `tbf` with `limit` and `burst`
  25 000 × N B, or `tc … action police`.
* **m4.** The pilot checks only the link. At N = 64, the WS and WT arms put 64 headless Chromium sessions on cores 1–3.
  One uncounted visit per arm at N = 64 in the pilot would show, before the count, whether the clients saturate.
* **m5.** No `design.md` Open entry points at the page (`docs/server/` has no `design.md`). NATIVE-LOAD-RUN's brief
  moves `docs/native/design.md` and `docs/transport/design.md` anyway.
* **m6.** If P6 holds (a vanished WebSocket reader keeps its place past 120 s), that is a waste the server pays for.
  By the queue file's first rule, the run row appends its fix and review, for example a write timeout on the
  WebSocket path.
* **n1.** `main.rs:200` calls `Session::close`, and that function calls `connection.close(0, "done")`
  (`transport.rs:101–102`). On an exit through `?`, the connection is dropped, and quinn closes it implicitly. The
  `wait_idle` gap is the same either way, so the fix row stands.
* **n2.** Two sentences in the plain-prose paragraph overstate:
  * "About five times as often as Chrome" is stated as fact, but A1 says the rate may be under 350 a MB.
  * "Ten or more megabytes" has measured lows of 8.8 MiB and 5.24 MB.
