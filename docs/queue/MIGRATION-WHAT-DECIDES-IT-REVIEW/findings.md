# MIGRATION-WHAT-DECIDES-IT-REVIEW: findings

*2026-12-31, blind (the reviewer wrote none of the work). Reviewed `claude/migration-what-decides-it` at `92784a59c9`
(draft PR 1105): `docs/transport/evidence/migration-by-the-system.md`, `lab/migration/` (README §The second table),
`docs/transport/design.md`, `docs/lines/app.md`. Run first, then read.*

**Fixture of the rerun:** one cloud container (another than the author's), Linux, no IPv6 in its kernel, iproute2
installed for the run, veth links in network namespaces, the branch's debug build (quinn 0.11.11 / quinn-proto 0.11.19 /
quinn-udp 0.5.16 from `lab/migration/Cargo.lock`), up to 40 processes at once. Behaviour only; no time here is a phone's.
Raw rows beside this file: `second-table.txt`, `receives.txt`, `mutants.txt` (made by `mutants.sh`).

## Verdict

**Does not hold yet: B1 (a kernel sentence wrong at its source) and B2 (the result's figure does not reach the choice
it moves).** Every measured row reproduces, every share recomputes, every mutant fails; the answer at the top of the
page stands. One fix row and its review are appended.

## What was rerun (*measured*)

* Second table, 5 runs a case, side by side: `gap-short`, `gap-long`, `gap-reader`, `route-moves`, `same-address`,
  `tcp` **30 of 30 pass**; `moves-ipv6` cannot run here either (`RTNETLINK answers: Operation not supported`).
  The TCP counters agree with the page's: `IpOutNoRoutes` 697–710, `TcpRetransSegs` 0, `backoff` 5, the server's `lte` 0 packets.
* Receive-only, run as written (`RUNS=10 ROUNDS=4 ROUND=0..3`, the four cases side by side):

| case | the page's rows, recomputed | the rerun | pooled, of 80 | predicted |
| --- | --- | --- | --- | --- |
| `receives-10` | 26 | 19 | 45 (56%) | 40 |
| `receives-50` | 26 | 24 | 50 (63%) | 40 |
| `receives-100` | 13 | 12 | 25 (31%) | 20 |
| `receives-full` | 40 | 40 | 80 | about 80 |

  The page's counts are exactly its rows'. Pooled, the spaced cases give 120 moves where 100 are predicted, 2.7 binomial
  standard deviations over (SD = √55 = 7.4, *derived*): the page's direction holds; its 10 ms excess does not reproduce
  (19 of 40 is the prediction's half). Moves came 24–149 ms after the cut's start (page: 6–152 ms).
* One mutant per new case, the reviewer's own (not the author's), 3 runs each, **18 of 18 fail**: `lte` back after 4 s
  (`gap-short` times out); idle limit 6 s (`gap-long` moves 279–478 ms after the return); keep-alive 3.5 s, past the
  idle limit (`gap-reader` times out); the client bound to its `wifi` address (`route-moves`: no new address);
  `wifi` back as 10.1.0.3 (`same-address`: a new address); `tcp` with `wifi` set down and up after 1 s, its address
  kept (the server reads to the end).
* Packet numbers: `qlog_runs.py` on the raw files gives the page's runs (`moves` 0..326 with 14, 106, 230 missing,
  none of them in the client's `packet_sent`; `reconnects` 0..220 then 0..114).
* The page's §2 predictions are as pushed at `7e35c6c3bf` (01:15 UTC) before the rows' commit `1f2dc78d9e` (01:22);
  the one later edit, a citation, is marked as such. Nothing outside `lab/` and `docs/` changed. Comment budget ok.

## Blockers

**B1. TCP: the counter the run reads is not the retransmissions' (page §4 "TCP, what the brief's expectation missed";
README second-table results).** The page says "The retransmissions are made but never leave" and that the refusal
"counts in `IpOutNoRoutes` … which is what the run reads". *Source*, Linux v6.18 (fetched 2026-12-31; `route.c` and
`ip_output.c` match the page's sha256 prefixes): a retransmission is refused earlier, in `__tcp_retransmit_skb`,
`net/ipv4/tcp_output.c:3522`:

> `if (inet_csk(sk)->icsk_af_ops->rebuild_header(sk)) {` / `err = -EHOSTUNREACH; /* Routing failure or similar. */`

`inet_sk_rebuild_header` (`net/ipv4/af_inet.c`) calls `ip_route_output_flow`, the same `route.c` check the page
quotes, and on failure sets `sk_err_soft` and returns: no `IpOutNoRoutes`, and `TCP_MIB_RETRANSSEGS` (`:3580`) is never
reached. So `IpOutNoRoutes` 698–711 in 7 s is about one per 10 ms write: the client's *new* segments, refused in
`__ip_queue_xmit`, not its retransmissions. `backoff 5` comes from the RTO only where a segment was in flight at the cut
(`ss` shows `unacked:1 lost:1` in some runs); in the runs with nothing unacked it is the probe timer's
(`tcp_send_probe0`, `tcp_output.c:4576`), and nothing was retransmitted at all. The conclusion stands (nothing leaves
over `lte`; TCP reconnects); the mechanism sentence and the counter's reading are wrong.
*And the page's untried branch, measured by the `tcp` mutant:* with `wifi` set down, its address kept, the server's
`lte` received 5 packets after the cut, `TcpRetransSegs` 2–3, `IpOutNoRoutes` 0, 3 of 3: the old address's
retransmissions do leave over `lte` when the address stays on the host (§7's last-but-one limit can close with it).

**B2. The new figure does not reach the choice it moves** (queue rule *A new figure reaches the old choices*). The
page's §6 finds a reader's longest wait after a change is its keep-alive interval. The product's native client pings
every 15 s (`docs/native/design.md` §Decided: "the client pings every 15 s (`KEEP_ALIVE` in `transport.rs`)"), and
`docs/native/design.md` §Open 2 lists "neither, with a client keep-alive under the idle timeout that lets the
connection move by itself" with "*Evidence so far*: none run". Neither line names this page; with 15 s, an idle
reader that owes no acknowledgement at a change waits up to about 15 s for its move (*derived* from §3–§4, not run at
15 s). The branch touches only `docs/transport/design.md` beside the page.

## Minors (for the gathering row; the fix row may take them at no cost)

* m1. §2 cites `config/transport.rs:546` for the threshold 1: that is `AckFrequencyConfig`'s default, the value "we will
  request the peer to use" when the ACK-frequency extension is on. The value in force without it is
  `PendingAcks::new`, `connection/spaces.rs:651` (`ack_eliciting_threshold: 1`). Same number.
* m2. §2's correction says "RFC 9000 §13.3, below", but no §13.3 quote follows on the page.
* m3. "40 moments spread evenly over the server's spacing": `run.sh` counts the offset from the client's `connected`
  line, found by a 50 ms poll (`within_10s`), not from the server's send phase; the phases are in effect random. The
  binomial SDs the page uses already assume that: say it.
* m4. §3's *derived* fit of the 10 ms share, (10 + 3)/20, rests on one sample the rerun does not repeat (19 of 40):
  drop it or give the pooled 45 of 80.
* m5. `restored` is written after its commands, so "moved N ms after the return" counts from their end; the rerun saw
  −1 ms once. §7 names the cut's timing only.

## What could be cut

* `rows/2026-12-31-qlog/gap-reader-cut.gz` and `-restored.gz` (45 and 50 bytes, one timestamp each): two lines in
  `rows/2026-12-31-gap-reader-qlog.txt`.
* Nothing in the code: each new case is a variant of `run.sh`'s `cut`/`restore` and one `Case` row; `qlog` stays a
  non-default feature as the brief asks.

## For the owner, in plain words

The test does what it claims: I ran every case again on another machine and they behave the same, the counts in the
page add up from its raw files, and each test fails when I break what it checks. Two things need fixing before it is
accepted. First, the page explains *why* a TCP connection sends nothing after Wi-Fi goes with the wrong part of Linux:
the conclusion (TCP cannot carry on; it must reconnect) is right, but the counter it reads counts new data, not resent
data. Second, the page's main lesson — an app that is only reading waits as long as its keep-alive after a network
change — is not yet written next to our own app's choice, which pings every 15 seconds; that means up to about 15
seconds of waiting, and the native design page should say so.
