# NATIVE-FIRST-VERSION-REVIEW: findings

2026-12-23, blind (this session wrote none of it), of `claude/native-first-version` `389b418df` (draft PR 753 into
`claude/release-v0`): `docs/native/evidence/first-version.md`, `docs/native/design.md` §First version and §Open 2,
`docs/lines/native.md`. Theory only; nothing was built or run, here or there.

## What was checked, and holds

* **Quotes, fetched 2026-12-23.** The Android pages: `NetworkCallback` (`onLinkPropertiesChanged`; `onLosing`'s "not
  guaranteed to be called before `NetworkCallback.onLost`"; `maxMsToLive`), `LinkProperties` (`getLinkAddresses`,
  `getNat64Prefix`), Doze, the cached apps freezer. Apple's *Extending your app's background execution time*: "That
  method" is `applicationDidEnterBackground(_:)`. All are verbatim. In the freezer quote, the "…" joins a lead-in
  ("…includes the following robust behaviors:") to a bullet below it. The repo's own sources were read at `389b418df`:
  `server.rs:150` (`endpoint.close(…, b"server stopping")`), `docs/WIRE.md` (16 places per address and 256 in all, a
  Retry once half are taken, the place held to the 30 s idle timeout), `docs/ARCHITECTURE.md` §Re-dial and re-issue,
  `downloader.js` (`stallMs: 3000`, `tries: 6`, `redialMs: 1000`, the dial's deadline doubling at `:919`,
  `networkChange` `redial`/`recycle`, `retire()` inside `recycle()`, `:1050`), `controller.js` (`VIEW_MEMORY` 256 MiB,
  `owedBehind`), `docs/client/design.md` (100 ms, three ahead for each one behind). quinn 0.11.11's
  `Endpoint::rebind` is at `src/endpoint.rs:243` in the crates.io tarball.
* **Numbers recomputed** from *SD* at `5b6df4623` and *CD*. The wait 0.32–0.74 s is `S_b` 0.08–0.23 plus `2R + X(F)`
  0.24–0.51. `k = 1` holds while `D_os` < 0.937 − 0.74 = 0.197 s, and `k = 2` while `D_os` < 1.134 s. The cine `k` is
  0.32/0.04 to 0.74/0.04, so 8 to 19. The memory window: 2²⁸ / (1142·1785·2) = 65.8 frames, so `dbts_a1`'s 56 frames
  fit whole; a 512² 16-bit series holds 512 frames, 383 of them ahead. `ΔX` is *SD* §1's corrected 0.03–0.09 s and
  0.06–0.12 s. At the trial's link, half of 607 kB at 20 Mbit/s is 0.12 s, and 240 000 B / 20 Mbit/s = 96 ms ≥ `R`, so
  there is no stall. *CD* gives 937 ms, `k = 3` in 7 of 8 rounds and `k = 4` in all.
* **Plan items (1)–(6)** are each present. Labels are given throughout. Emulation is never quoted as a phone's time.
* **Scope.** The diff touches only `docs/native/` and `docs/lines/native.md`. A scratch merge onto `claude/release-v0`
  `987a442d2` is clean, and the gate's line-doc size step passes on it (`native.md` is 10 658 bytes).

## Blocker

**B1. §5 cannot read P4's make-before-break claim as written: the arm runs below the page's own rule 2, and B-dead's
prediction misses a term.**

(a) *Source, `lab/switch-client/src/run.rs` at `389b418df`.* `make_before_break` awaits the new handshake
(`self.redial(started).await`) inside `on_signal`, which runs inside the run's one `tokio::select!` loop. The pace
tick lives in that same loop, with `MissedTickBehavior::Skip`. So while the dial runs, the reader asks nothing, and
the old connection's `close_old_once_paid` waits too. Rule 2 of §3 has new asks go to the new connection only "from
the moment it is ready", which leaves the old connection to serve them until then. §5's build list does not name this
change. In every B cell the arm is therefore the tool's arm, not the design's. B-dead is hit hardest, because there
the dial runs for at least 1.5 s.

(b) *Source: quinn-proto 0.11.19, `connection/paths.rs` `pto_base` and `config/transport.rs` `initial_rtt` 333 ms.
The arithmetic is theory.* The handshake's PTO is srtt + 4·rttvar = 333 + 4·166.5 ≈ 1.0 s. With the new path dropping
everything for 1.5 s, the client's Initial goes out at 0 s, is resent at about 1.0 s (also lost), and is resent again
at about 3.0 s. The new connection is ready at about 3.0 s + `R`, which is after the old path's 2 s life. Even the
design as written then has asks owed on a dead old connection with no new connection, for about a second. A k = 1
reader at 937 ms shows a late frame in some phases, in both make-before-break and plain reconnect. The prediction "B-dead: make-before-break shows no
late frame, plain reconnect shows one" therefore does not follow from §2. As written, the cell measures quinn's
Initial backoff.

*Fix:* (i) add the dial off the event loop to §5's build list: new asks go on the old connection until the new one is
ready, and the reader's due times follow the pace's schedule, not the delayed ask; (ii) redo B-dead so that it
separates the arms. One way is a dead window shorter than the first PTO (for example 0.5 s), with the predicted ready
time written out. Another is to keep 1.5 s and predict with the PTO. The choice and its arithmetic are the fixer's.

## Majors (same section, fold into the fix)

* **M1. P4's B-jump magnitude.** P4 predicts "by about one handshake", which is `R` = 80 ms at the trial's link. §2's own
  table gives plain reconnect `D_rt + 2R + X(F)` against make-before-break's remaining `X(f)` on the old path. That
  difference is about `D_rt` + 0.16 + 0.12 s, so 0.3 s or more (derived). The 100 ms refutation line survives. The
  prediction's number does not, and the trial would report a miss that is the page's own arithmetic.
* **M2. The switch's phase in W-read and B-read is not fixed.** P1's own wait (≈ 0.64 s) leaves 0.3 s against `P` =
  0.937 s. A frame asked just before the switch has already used part of its `P`: a switch that falls when 0.30–0.33 s
  of the frame's delivery is gone makes it late by up to about 25 ms (derived, about 3–4 % of phases). Seed the phase
  in the pace cycle and log it, as W-jump logs `f/F`. P1's refutation at "more than 1 of 12" can stand.

## Minors

* m1. `quic.migration(true)` is at `server/src/transport/server.rs:297`, not `:293`.
* m2. §Fixtures says "quinn 0.11.19 as the lab pins it". The lab pins `quinn` 0.11.11 and `quinn-proto` 0.11.19, both
  patched (*NM* §2).
* m3. §1's Wi-Fi-lost row gives `onAvailable(mobile)` at 0.08–0.23 s, labelled *measured*. *SD* §1 measured the OS's
  default moving, which is `S`. The callback arrives at `S + D_os`, and `D_os` has no row, as §2 itself says.
* m4. Rule 2 says `onLosing` reaches only a callback registered for that network, "not the default network's", and
  cites *NM* §1. Neither *NM* §1 nor the Android page (fetched 2026-12-23) says this. Label it *theory*.
* m5. P1 uses `D_rt`, a term the page never defines (it is the rtnetlink trigger's delay, standing for `D_os`).
* m6. §1's app-away row: Rust's `Instant` docs say "it is also not specified whether system suspends count as elapsed
  time or not". They list `CLOCK_MONOTONIC` on UNIX. The page's "does not count a suspend" is labelled *theory*, as it
  should be. It could quote that sentence.

## Verdict

Blocked on B1: §5 is a pre-registered protocol, and NATIVE-FIRST-VERSION-TRIAL runs it as written. NATIVE-FIRST-VERSION-FIX
(B1, M1, M2, m1 to m5 if cheap) and NATIVE-FIRST-VERSION-FIX-REVIEW are appended, and the trial now needs the fix
review. §1 to §4 and §6 hold, and so does the first version's design itself (design.md §First version). Not merged.
