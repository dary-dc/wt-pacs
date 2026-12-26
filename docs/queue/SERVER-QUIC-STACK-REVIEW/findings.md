# SERVER-QUIC-STACK-REVIEW: findings

*2026-12-26, blind (§Reviews): this session wrote none of the work. Reviewed `docs/transport/server-quic-stack.md` on
`claude/server-quic-stack` at `72f87eb50` (draft PR 935) against SERVER-QUIC-STACK's brief and plan. Theory only, nothing
built or run. Sources re-read 2026-12-26 from crates.io's tarballs (quinn-proto 0.11.19, quinn 0.11.12, noq 1.7.0, noq-proto
1.7.0, wtransport 0.7.2, wtransport-proto 0.7.2, web-transport-quinn 0.15.0, web-transport-noq 0.6.0, web-transport-proto
0.8.0, quiche 0.30.2), crates.io's version API, rustsec.org's pages. Two advocates, each a subagent that wrote none of the
work: [`advocate-stay.md`](advocate-stay.md), [`advocate-leave.md`](advocate-leave.md). A point below marked "advocate's"
was not re-checked by this session.*

**Not ready: one blocker, fix row SERVER-QUIC-STACK-FIX and its review appended.** Not merged (the row's rule).

## What holds (re-read at source)

* quinn's BBR "Experimental! Use at your own risk." (`congestion/bbr/mod.rs:19`); Cubic the default (`config/transport.rs:400`).
* quinn's pacer is fed the window, not the rate (`connection/mod.rs:627–633`; `pacing.rs:92` `window as f64 * 1.25 *
  elapsed_rtts`); `pacing_rate` reaches only the stats (`paths.rs:204`); units bits/s (`congestion.rs:95`) against noq's bytes/s (`:144`).
* noq's pacer takes the controller's rate first (`pacing.rs:89–111`); noq's `bbr3` is marked experimental (`bbr3/mod.rs:271`),
  7 155 lines, 24 tests (recounted).
* noq has quinn's re-rank gap: `set_priority` sets the field only (`streams/mod.rs:398–410`), and its own test says so ("The
  initial send still uses high priority since it's queued that way", `:1657–1659`).
* RustSec: twelve quinn-proto advisories, ten in 2026, each patched at ≥0.11.14 to ≥0.11.19. wtransport's README quote verbatim.
  web-transport-proto's draft ids at `settings.rs:72–80`. Release counts of noq, noq-proto, web-transport-quinn, -noq, wtransport.
* Stack-bound lines recomputed: 1 618 code, 3 513 test, excluding `websocket.rs` (see M4).

## Blocker

**B1. quinn's stack, not one controller, lacks the spurious-loss undo, and it binds Cubic (page l.24–25, l.98, l.132–134, §7).**
The page's central split says what quinn denies "binds a BBR, not Cubic". quinn-proto 0.11.19's congestion code has no
spurious-loss signal (`grep spurious src/congestion*`: none). noq-proto 1.7.0 has one in its trait, "Packets were incorrectly
deemed lost … because of packet reordering" (`congestion.rs:82–86`), raised by `detect_spurious_loss` (`connection/mod.rs:2995`),
and noq's Cubic, not marked experimental, restores its pre-cut state on it (`cubic.rs:203`, `:243–249`). This repository has
measured what that costs on quinn's Cubic: 8.22× the fill under ±2 ms reordering, 23.68× under ±10 ms, and at ±2 ms "*one*
congestion event is worth that much" (4.2×) (**measured**, lab relay, no radio: `transport-conclusions.md` §*reordering*
table and the paragraph under it). Whether a radio link reorders as that fixture does is not settled there; the page must still
put this gap on the stack's side of its split, say which options close it (D in the stack; A–C only with a further carried
patch), and say whether it moves §6. *Theory* whether noq's undo would recover the 4.2× (it does if those losses are later acked).

## Major

* **M1. D's port is four quinn patches, not three (l.116, l.138).** noq 1.7.0 keeps the constants `quinn-0.11.11-mtu-gso`
  changes (`noq-1.7.0/src/connection.rs:2050` `MAX_TRANSMIT_DATAGRAMS: usize = 20`, `:2057` `MAX_TRANSMIT_SEGMENTS … 10`).
  Both advocates. The probe-every-space and port-only-mapped gaps are in noq too (leave advocate's).
* **M2. Option C is larger than "one branch … tens of lines" (l.115, l.137).** noq's `delay_at_rate` is `pacing.rs:179–229`
  and `rate_capacity` `:237–252`, about 67 lines besides the branch, and quinn's `delay` takes a window, not the metrics, so
  its signature and caller change; the bits/s to bytes/s unit and `send_quantum` are not counted. Say "about 70 lines and a
  signature change", or estimate it.
* **M3. "No per-packet send record" overstates the trait's gap (l.24–25, l.102, l.114 "denied").** quinn calls `on_ack` once
  per acknowledged packet with its send time and size (`connection/mod.rs:1618–1624`), and `on_sent` per transmit with its last
  packet number (`congestion.rs:20`). What is missing: the lost packets' numbers (`on_congestion_event` carries bytes only,
  `:54–60`) and the packet number on an ack. The pacer gap is a coupling to the window, not a rate out of reach.
* **M4. The WebSocket path names wtransport (l.55–58).** `websocket.rs:40` `use wtransport::Identity;` (its TLS, `:90`, `:104`),
  and it imports `server.rs`'s `bind_any`, `forward`, `parse_opening_ask`, `Sessions` and `link::Link` (`:6–8`). "Shares no
  code … names no QUIC type … carries over unchanged in every option" is false at source; a move touches it (small: the
  identity type and the shared helpers).
* **M5. The brief's "resets" is not in the frame (§5).** No column or line on stream reset (RESET_STREAM, STOP_SENDING, or
  RESET_STREAM_AT) for any option. Also "what of our tests would carry over" is given as a size, not an answer.
* **M6. wtransport's draft ids, and D's WebTransport cost (l.15, l.74–78, l.116, l.147).** wtransport 0.7.2 advertises only
  the pre-draft-06 ids (`wtransport-proto settings.rs:247–248`, `0x2b60_3742`, `0xc671_706a`); the browsers negotiate with it
  today (**measured**, `design.md` §Open *Browsers beyond Chromium*). The page's wtransport row should say so. web-transport-quinn
  and web-transport-noq share their server API (`Request::accept`, leave advocate's), so D's "new WebTransport layer" is the
  same change as A's wtransport-to-web-transport-quinn contingency. Whether web-transport-noq needs our early-SETTINGS patch
  stays "not read" until checked; the leave advocate reads that it does not (derived, not checked here).

## Minor

* m1. The server runs quinn **0.11.11**, not 0.11.12 (`Cargo.lock`, `scripts/patch_crate.sh:20`) (l.37, l.64).
* m2. Six quinn-proto releases in 2026 run from 0.11.14 (03-09), not 0.11.15 (l.64); 0.1.0 2018-10-02 puts it in its ninth year (l.23).
* m3. l.82 "none of 80 … overflowed" under `cubic-restart`: the cited table has 0 of 40, the worst 797 datagrams
  (`far-jump-two-modes.md:117`).
* m4. The advisory record without its shape: five of 2026's ten rated high, -0341 a bypass of -0185's fix, -0524 client-only
  (advocates', from rustsec.org); and quinn-proto went 194 days without a release (2025-08-27 to 2026-03-09), the page's own
  l.146 trigger.
* m5. noq has been 1.0 since 2026-06-15; its user base is a fraction of quinn's (crates.io reverse dependencies 31 against 803,
  advocate's); "RustSec lists none" for a nine-month-old crate is no evidence either way.
* m6. Upstream quinn `main` was not read (it has added a spurious-congestion hook, per the stay advocate, unpinned): say
  "not read", since it bears on B1 and §6's "quinn upstream takes a pacer".
* m7. Porting `loss_bound.rs` to noq as is would pace it 8× fast (`metrics()` passes the inner rate through, `:141–145`; bits/s
  against bytes/s), derived: a hazard D's cost should name.

## The advocates in one line each

* **Stay:** the measured best (`cubic-restart`) is a window controller that loses nothing on quinn; noq swaps one experimental
  BBR for another on a younger, smaller-user fork that inherits quinn's code and its bugs; C is cheap and flag-guarded.
* **Leave (noq):** quinn's gaps reach Cubic on reordering links (B1); wtransport is pre-draft-06 and "not … production-ready",
  so the WebTransport layer moves on every branch; noq releases steadily at 1.x and its pacer, trait and Cubic are what a
  wireless server wants.

The recommendation (stay, decide the controller apart) may survive B1, but as written it rests on a split B1 breaks, so
CONTROLLER-DECISION should read the fixed page.

## For the owner, in plain words

The page says the only immature part of quinn is its BBR, and that the rest of quinn is fine for wireless readers. Most of
that checks out at the source. One thing does not. When a wireless link delivers packets out of order, a sender can
wrongly decide some were lost and slow down. The fork noq notices the mistake afterwards and undoes the slowdown, even for
plain Cubic. quinn cannot notice it, whichever controller we choose. Our own lab runs on quinn's Cubic have already shown
that one such mistake can make a transfer several times slower. So the page must count this as a gap in quinn itself and
weigh it before it recommends staying. The other corrections are smaller. Moving to noq costs one patch more than the page
says. Patching quinn's pacer costs about 70 lines, not a handful. The WebSocket path is not entirely separate from the QUIC
library. Our WebTransport library still speaks only the oldest draft's settings. None of this was run; it is all read from
the code.
