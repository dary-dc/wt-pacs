# NATIVE-FIRST-VERSION-FIX-REVIEW: findings

2026-12-23, blind (this session wrote none of the work), of `claude/native-first-version` `377388818` (draft PR 753 into
`claude/release-v0`) against its parent `389b418df` and `docs/queue/NATIVE-FIRST-VERSION-REVIEW/findings.md`. Theory
only. Nothing was built or run, here or there.

## Each finding, closed or not

* **B1(i), closed.** §5's build list now names the change first: the dial moves off the run's event loop, the pace keeps
  asking on the old connection until the new one is ready, and due times follow the pace. §3 rule 2 says the same ("A
  dial never holds the reader's asks back"). The source claim holds at `377388818`: `lab/switch-client/src/run.rs`
  `make_before_break` (`:334`) awaits `self.redial(started)` (`:343`). It is reached from `on_signal` (`:243`) inside the
  one `tokio::select!` (`:116`) that holds the pace tick, set to `MissedTickBehavior::Skip` (`:111`).
* **B1(ii), closed.** The dead window is 0.5 s, under the first handshake PTO, and the prediction is written out.
  *Source*: quinn-proto 0.11.19 from crates.io, sha256 `0e750cca55fe4f04…`, the same as `scripts/patch_crate.sh`'s
  checksum. `paths.rs:331` `pto_base` = `get() + max(4·var, granularity)`; `paths.rs:307` `var: initial_rtt / 2`;
  `config/transport.rs:384` 333 ms; `connection/mod.rs:1832` `backoff = 2^pto_count`. Neither of the lab's two patches
  touches a client's timer. `probe-every-space` is server-only, and `port-only-mapped` is the path reset.
  *Derived, recomputed*: first PTO 333 + 666 = 999 ms, then 2.0 s more. An Initial lost at `D_rt` < 0.5 s is resent at
  `D_rt` + 1.0 s. That copy is delivered, so the connection is ready at ≈ `D_rt` + 1.08 s, inside the old path's 2 s.
  Plain reconnect's owed frame lands at `D_rt` + 1.08 + 0.32 s, due at 0.937 − `φ`, so it is late by
  `D_rt` + 0.47 s + `φ` (0.465 unrounded), well over the 100 ms line. Make-before-break with the build fixed asks
  at the next tick (`P − φ` ≥ 0.64 s) on the old path, which lands by 1.26 s < 2 s. The tick after (≥ 1.57 s) falls after
  ready, so none of its frames is late. The arms separate as P4 says.
* **M1, closed.** P4's B-jump gap is `D_rt + 2R + ΔX` from §2's table. At the trial's link it is 0.16 + 0.12 = 0.28 s +
  `D_rt` (`X(F)` = 593 KiB × 8 / 20 Mbit/s = 0.243 s, half of it 0.12 s).
* **M2, closed.** `φ` is drawn from the seeded generator, uniform over 0 to `P` in W-read and B-read, and logged. P1's margin
  is recomputed. A reconnect arm lands at 0.60 s + `D_rt` and the frame is due `P − φ`, so it is late for
  `φ` > 0.337 − `D_rt`, at most by `D_rt` − 0.017 s. At 40 ms that is 0.023 / 0.937 = 2.5 % of rounds; the page says
  "about 3 %". The refutation line, `φ` under 0.30 s − `D_rt`, keeps 37 ms clear of that band.
* **m1 to m5, closed.** `quic.migration(true)` is at `server.rs:297`. The lab pins quinn 0.11.11 and quinn-proto 0.11.19
  (`Cargo.lock` `:2335`, `:2354`), both patched. §1's row gives `S + D_os` with `D_os` no row. Rule 2's `onLosing`
  remark is labelled *theory*. `D_rt` is defined in §5's fixtures. m6 was left, as the brief allowed.
* **Nothing else changed.** The diff (2 files, +37 −16) touches §1's row, §3 rule 2, §4's line pointer, §5 (fixtures, the
  B-dead cell, the phase, the timer paragraph, the logs, P1, P4, the build list, where "two" was dropped before
  "logs"), §Fixtures and `docs/lines/native.md`. `design.md` holds no line that moved: its trial line names §5 only.
* **Merge.** A scratch merge of `377388818` onto `claude/release-v0` `987a442d2` is clean (`14265a8d4`). The gate's
  line-doc size step passes on it, with `native.md` at 10 802 B and no line doc over 12 288 B. No CI check run is attached
  to `377388818`, and the change is docs only.

## Notes (none blocks)

* n1. The fix's limit "wtransport's own client default is not read" can close. The switch client does not dial through
  wtransport. `wire.rs:33` builds `quinn::ClientConfig::new(…)`, which takes quinn's `TransportConfig::default()`.
  `lab/switch-client/src` sets no `initial_rtt` (grep). The 333 ms holds on the trial's path (*source*).
  wtransport 0.7.2's own client also uses `TransportConfig::default()` (`config.rs:876`).
* n2. "Ready" at one `R` holds for this tool: `wire::open` is raw QUIC, then a local `open_bi`, with no CONNECT
  round trip.
* n3. `docs/lines/native.md` on the branch still says "its review next". The trial row's branch, which starts here, updates it.
  This review pushes nothing to the author's branch.

## Verdict

No blocker. B1, M1, M2 and m1 to m5 are closed, and nothing else changed. §5 can now be run as pre-registered. Not merged, as the row
says. ready to merge: `claude/native-first-version`, `377388818`.
