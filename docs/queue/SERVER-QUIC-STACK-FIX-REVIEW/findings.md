# SERVER-QUIC-STACK-FIX-REVIEW: findings

*2026-12-26, blind (§Reviews): this session wrote neither the page nor its fix. Reviewed `claude/server-quic-stack`
`72f87eb50..1a1f5c5be` (two commits, draft PR 935: `docs/transport/server-quic-stack.md`, `docs/transport/design.md`'s
§Open line, `docs/lines/transport.md`) against `docs/queue/SERVER-QUIC-STACK-REVIEW/findings.md` and the fix row's plan.
Theory only, nothing built or run. Sources re-read 2026-12-26: crates.io tarballs quinn-proto 0.11.19, noq-proto 1.7.0,
noq 1.7.0, wtransport 0.7.2, wtransport-proto 0.7.2, web-transport-quinn 0.15.0, web-transport-noq 0.6.0,
web-transport-proto 0.8.0; quinn `main` cloned at `72f03d462` (2026-12-22); crates.io's API; the IETF archive's
draft-ietf-webtrans-http3-05 to -08 text; this repository at `f238db911` for the line counts and `websocket.rs`.*

**No blocker. Ready to merge: `claude/server-quic-stack`, `1a1f5c5be`** (not merged: the row's rule). Four minors, for
the gathering row (§Rules of this file: a doc's wording is a minor, no fix row for it alone).

## Each finding

| finding | verdict | where | at source |
| --- | --- | --- | --- |
| B1 spurious-loss undo is the stack's | **closed** | §1 bullet 2, outcome table, §3, §4 row and paragraphs, §5 column, §6 "Does B1 move it?", §7, design.md | 0.11.19: no `spurious` under `src/congestion*`. `main` `72f03d462`: `congestion.rs:63–67` verbatim, `connection/mod.rs:1537–1539`, `:1636–1660` (all deemed lost acked), `cubic.rs:239–245`; `531ca90e` committed 2025-10-07 (authored 07-02), 92 insertions in 6 files, an ancestor of `72f03d462`; `main` is 0.12.0; crates.io's newest quinn-proto 0.11.19. noq `congestion.rs:82–86`, `connection/mod.rs:2995`, `cubic.rs:203`, `:243–249`. The cost (8.22×, 23.68×, 1.01×, 1.03×, 4.2× "*one* congestion event") verbatim in `transport-conclusions.md` §3 *Reordering, not jitter*. §6's "not to D" is argued with the cost of each side; the deciding cell is named |
| M1 four patches for D | closed | outcome table, §5 D, §6 | noq `connection.rs:2050` `= 20`, `:2057` `new(10)` |
| M2 C's size | closed | §5 C, §6, §7 | `delay_at_rate` `pacing.rs:179–229`, `rate_capacity` `:237–252`; quinn's call passes `window()` (`connection/mod.rs:626–632`) |
| M3 the trait's gap | closed | §1, §4 row and paragraph, §7 | `on_ack` per packet with `time_sent`, `size` (`connection/mod.rs:1618–1624`); `on_congestion_event` bytes only (`congestion.rs:54–60`) |
| M4 `websocket.rs`'s ties | closed | §2 | `:40` `use wtransport::Identity;`, `:6` `link::Link`, `:8` the `server.rs` helpers (also `log_origin_refusal`, `log_series_refusal`, `unbound_socket`, unnamed: harmless); its 26 test lines touch none |
| M5 resets, tests | closed | §4 row, §5 column, §2 | wtransport `stream.rs:92`, `:102`, `:152`; web-transport-noq `send.rs:55`, `:63`, `recv.rs:66`; web-transport-quinn `send.rs:70`, `:80`, `recv.rs:70`; no RESET_STREAM_AT in 0.11.19, noq-proto 1.7.0 or `main`. Test lines recomputed: `server.rs` 2 981, `restart`+`loss_bound`+`tuning` 402 |
| M6 draft ids, shared API | closed as asked; see n1 | §3, §5 A and D, §6 | `settings.rs:247–248` as quoted; `Server::accept` noq `server.rs:163`, quinn `:170`; `Request::accept` noq `:197` |
| m1 quinn 0.11.11 | closed | §2 | — |
| m2 releases from 0.11.14, ninth year | closed | §1, §3 | crates.io: 0.11.19 2026-09-30 newest |
| m3 0 of 40 | closed | §3 | `far-jump-two-modes.md` table: 29, 27, **0** (most 797) |
| m4 advisories' shape, 194 days | closed in §3 and §5 A; see n2 | §3 | labelled as the review's reading, not re-read |
| m5 noq's age and users | closed | §5 D | crates.io: reverse dependencies quinn 803, noq 31 |
| m6 `main` read | closed | header, §3, §4 | pinned `72f03d462`; `max_outgoing_bytes_per_second` `dc864005` committed 2026-04-08; `:654–660` still passes the window |
| m7 `loss_bound.rs` 8× fast | closed | §5 D | units bits/s (quinn `congestion.rs:95`) against bytes/s (noq `:144`) |

**Nothing else changed** but what the rules require: the queue-row names left the page (CLAUDE.md §Names; none remain in
the three files' changed lines), "§7 says what would change it" became §6 (the section that does), "by this row" left §Sources.

**The merge.** A scratch merge onto `claude/release-v0` `2c2fc1849` is clean; `docs/lines/transport.md` is 12 286 bytes,
under the gate's 12 288. The gate was not run here (the fix row found this container stops at its prerequisites: no
WASM build); CI's gate on `1a1f5c5be` was in progress at 02:12 UTC (native and parts green; lab, product, deploy running), not read to its end.

## Minor

* **n1. wtransport's ids are draft-02's and draft-07's, not "only the pre-draft-06" (§3, §5 A, §6, §7).** At source:
  draft-ietf-webtrans-http3-06 registers only `0x2b603742`; -07 and -08 register "Setting Name: WEBTRANSPORT_MAX_SESSIONS
  Value: 0xc671706a"; web-transport-proto 0.8.0 labels `0x2b603742` "used before draft 06" and `0xc671706a` "Legacy
  WebTransport session limit" (`settings.rs:72–77`). That agrees with design.md's measured "draft-02 and draft-07
  negotiate". The review's M6 carried the error and the fix copied it. What stands: wtransport has neither draft 14's
  `0x14e9cd29` nor draft 15's `WT_ENABLED`. §6's trigger and the recommendation do not move; §7's "speaks only the
  oldest draft" should read "speaks only drafts from before 14".
* **n2. §6's "a quinn release stopping for months: D" has already happened once** (194 days, 2025-08-27 to 2026-03-09,
  now on the page): say why it does not fire on that record (it ended with the fixes released), or bound it.
* **n3. The measured cost's fixture** omits the 80 ms round trip and 20 Mbit of `transport-conclusions.md`'s cells (§4).
* **n4. wtransport's lines map reset `:92`, stopped `:102`, stop `:152`**; the page lists "reset, stop, stopped".

## For the owner, in plain words

The corrected page now says what the review asked: released quinn cannot undo a slowdown caused by packets arriving out
of order, whatever controller it runs; quinn's own development line and the fork noq can. Every quote the page added
was found at the source as written, and the recommendation to stay on quinn is argued afresh rather than kept by
default: the fix is quinn's own code, about 90 lines to copy, and is worth copying only if readers' paths do reorder,
which the next lab row measures. One sentence still overstates: our WebTransport library speaks an old draft's settings
plus one from draft 7, not only the oldest, which is what our browser tests already showed. That and three smaller
wording points can wait for the end-of-queue tidy; none changes the advice. Nothing was built or run.
