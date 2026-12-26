# Advocate: LEAVE quinn, for noq (option D)

Read 2026-12-26 against the page at `72f87eb50`. Crates as extracted in the scratchpad, plus `noq` 1.7.0 and
`wtransport-proto` 0.7.2 fetched from static.crates.io. crates.io version lists and rustsec.org read the same day.
Labels: **S** source, **D** derived. Nothing built or run.

## Findings (against leaving)

1. **blocker, page l.24 ("both bind a BBR, not Cubic"), l.98 ("Cubic, `cubic-restart` and the loss bound lose
   nothing"), l.132 ("its gaps for us are four small patches").** quinn's trait cannot tell any controller that a loss
   was spurious. noq's can, and noq's *Cubic*, which is not experimental, uses that to undo the cut. **S**: noq-proto
   `congestion.rs:82-86` "Packets were incorrectly deemed lost … `fn on_spurious_congestion_event`"; `cubic.rs:203`
   "Save state in case this event ends up being spurious", `:243-249` restores it; it is called at
   `connection/mod.rs:2995-2999`. The word "spurious" appears nowhere in quinn-proto's congestion code (grep of
   `src/`). The repository has measured what this costs on quinn's Cubic: under ±2 ms reordering jitter, "*one*
   congestion event is worth that much" (4.2× the fill, 21 spurious losses a session), and under ±10 ms "~140 packets a
   session are still declared lost and the relay dropped nothing" (`docs/transport/transport-conclusions.md:1494-1511`,
   **measured**, lab relay, no radio). Reordering is what a Wi-Fi or LTE leg does (same file, l.1490-1491). **D**: the gap
   binds Cubic on exactly the readers the question is about, and no `Controller` impl of ours can close it on quinn.
   The table at l.93 lists `on_spurious_congestion_event` and then never weighs it.
2. **major, l.74-78 and l.147 (wtransport is a later contingency).** wtransport 0.7.2 advertises only the SETTINGS ids
   from before draft 06. **S**: `wtransport/src/driver/streams/settings.rs:28-30` `.enable_webtransport()` and
   `.webtransport_max_sessions(…)`. These map to `0x2b60_3742` and `0xc671_706a` (`wtransport-proto-0.7.2/src/settings.rs:247-248`).
   web-transport-proto names `0x2b603742` "WebTransport support flag used before draft 06" (`settings.rs:72-73`). It
   has nothing for draft 14's `WT_MAX_SESSIONS` or draft 15's `WT_ENABLED`. Add the README's "not considered completely
   production-ready" (`README.md:31`) and the move off wtransport is owed on *any* branch, not one that might happen
   later. **D**: once the WebTransport layer is replaced anyway, D's marginal cost over A is the QUIC crate and nothing
   else (finding 3). Whether today's browsers still accept the old flag is **not read**.
3. **major, l.15, l.116, l.138 (D needs "a new WebTransport layer").** web-transport-quinn and web-transport-noq expose
   the same server API. **S**: `Request::accept(conn: quinn::Connection)` (`web-transport-quinn/src/server.rs:222`)
   matches `Request::accept(conn: noq::Connection)` (`web-transport-noq/src/server.rs:197`), and the same holds for
   `ok`, `respond`, `reject` and `conn`. **D**: there is one WebTransport migration (off wtransport), and the
   quinn-or-noq choice under it is a crate swap.
4. **major, l.116 and l.143 ("the early-SETTINGS patch rewritten … whether it needs one is not read").** It can be read,
   and the answer is that no crate patch is needed. web-transport-noq's `Server::accept` waits for the whole handshake
   (`conn.await?`, `server.rs:179`). But `Request::accept` is public and takes a `noq::Connection`, and `Settings::connect`
   opens our control stream as soon as `open_uni` allows (`settings.rs:27-34`, `:57-67`). noq keeps
   `Connecting::handshake_data` and `into_0rtt` (`noq/src/connection.rs:134`, `:156`). **D**: the server can do in its
   own accept loop what our wtransport patch does (`handshake_data().await`, then `into_0rtt`, then
   `Request::accept`), so that patch goes from carried to zero. Unbuilt.
5. **major, l.115, l.137 (C is "a patch of tens of lines", "the size of noq's branch").** The branch alone is three lines,
   but it calls `delay_at_rate` and `rate_capacity` (`noq-proto/src/connection/pacing.rs:179-252`, about 70 lines). Those
   carry comments on two stalls that a naive version hits: "a slow rate polled frequently would never accumulate
   anything" (`:211-212`) and "re-arm the same interval on every poll and never retire, stalling the connection"
   (`:225-226`). C also omits three more pieces. The first is `send_quantum`, which noq applies in `poll_transmit`
   (`connection/mod.rs:1358-1370`) and quinn lacks. The second is the units: quinn's metric is "bits/s"
   (`congestion.rs:95`) and the pacer works in bytes. The third is the per-packet events and the spurious hook
   (finding 1). **D**: C for a paced BBR is four or more patches into quinn-proto's hottest code, and that is a fork in
   all but name. noq is that fork, maintained by others.
6. **major, l.66-70, l.132 ("a steady rate of fixed DoS advisories").** Two things are left out. First, five of the ten
   2026 advisories are rated HIGH (-0037, -0185, -0340, -0341, -0343), against two advisories in all of 2023-2025.
   Second, -0341 is a bypass of -0185's fix: "Versions before 0.11.15 are affected by the original, broader issue described in
   RUSTSEC-2026-0185" (rustsec.org advisory page). **S**, rustsec.org/packages/quinn-proto.html. "Steady" hides
   a rising rate and a fix that had to be fixed again.
7. **minor, l.146 (trigger: "a quinn release stopping for months").** **S**, from crates.io: quinn-proto went 0.11.13
   (2025-08-27) to 0.11.14 (2026-03-09), 194 days, and -0037 was issued the day the gap closed. The last release,
   0.11.19, was on 09-30, 87 days before the page's date. noq-proto has released 14 times, the latest 1.7.0 on 2026-12-09.
   **D**: the trigger has already fired once in the last 18 months.
8. **minor, l.22 ("a released crate in its eighth year") vs l.116.** noq has been at 1.0.0 since 2026-06-15 (**S**,
   crates.io) and has a semver-stable API. quinn is still 0.11.
9. **minor, l.96 (noq has "the same gap").** This is true of `set_priority` (`streams/mod.rs:398-410`). But noq's queue
   already keeps a reverse index and a `remove(id)` (`:543`, `:650-656`), so our re-rank there is roughly
   `remove` then `push_pending`, smaller than the 34-line quinn patch (**D**, unbuilt).

## Concessions (accuracy, against my side)

* l.116 says "three quinn-proto patches re-ported". It is four: noq keeps quinn's `MAX_TRANSMIT_SEGMENTS` = 10 and
  `MAX_TRANSMIT_DATAGRAMS` = 20 (`noq/src/connection.rs:2050`, `:2057`), so the GSO patch ports too. The
  probe-every-space and port-only-mapped gaps are both present in noq (`connection/mod.rs:3293-3298`, `:5828-5831`).
* noq's `bbr3` is "Experimental!" (`bbr3/mod.rs:271`). rustsec.org has no package page for noq or noq-proto (404),
  which is no evidence that it is clean. Its MAX_STREAM_DATA path does differ from quinn's: `ensure_remote` bounds it by
  `max_remote` (`streams/state.rs:888-901`). Whether noq carries the other 2026 fixes is **not read**.
* Multipath and NAT traversal (l.116) do nothing for browser readers, who do not speak them.

## The case

The owner asks about wireless readers. The page answers that the immaturity is "one controller", and that
the non-experimental default, Cubic, is unharmed by quinn's gaps. On wireless that is wrong at the source and by this
repository's own measurement. The loss a radio leg manufactures is reordering, which quinn declares as loss. Our
relay shows one such event costing quinn's Cubic 4.2× its fill. noq hands every controller a spurious-loss callback,
and noq's own non-experimental Cubic uses it to undo the cut. On quinn, no controller of ours can do the same (1).

So the stack choice is not separable from the controller choice in the way §6 claims. The gaps that matter on
wireless (rate pacing, send quantum, per-packet events, spurious undo) are stack features. quinn has none of them.
noq has all four in a 1.0 crate that releases every few weeks. Option C rebuilds them as four or more carried patches
in quinn-proto's send path (5).

The cost of D is overstated: the WT layer moves on every branch (2), the two moq-dev layers share one API (3), early
SETTINGS needs no carried patch (4). Left: a crate rename, the `Controller` signatures in `restart.rs` and `loss_bound.rs`
(`on_ack`/`on_congestion_event` gain `pn`, `is_ecn`, `largest_lost_pn`, `noq-proto/src/congestion.rs:37-76`), four
small re-ports (9).

**Recommendation (theory):** move to noq with web-transport-noq for the release, and keep Cubic or `cubic-restart` on it.
That gets spurious-loss undo with no experimental controller, and it leaves a paced BBRv3 open without a carried pacer. Before deciding,
run: (a) the `radio_link_cells.sh` reordering cells on noq's Cubic against quinn's, interleaved, to confirm the undo is
the 4.2× (the prediction); (b) the early-SETTINGS open through `Request::accept` on a 0.5-RTT connection.
