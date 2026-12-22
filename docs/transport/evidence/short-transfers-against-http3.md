# Why a stock HTTP/3 server finishes a short transfer sooner than ours

**The question.** On the lab host's real path (about 130-160 ms, about 53 Mbit/s), nginx's HTTP/3 delivered the 467 kB
ultrasound series 140-160 ms sooner than our server (C1f: 621-643 ms against 782-784, **measured**,
`claude/h3-host-build:docs/transport/evidence/h3-fetch.md`), both arms' first frame arriving together; the cause is
untested there, its candidates named: pacing, the slow-start exit, acknowledgement handling.

**The decision it serves.** Whether our server pays a fixable cost on every transfer short next to the path's
bandwidth-delay product (a first picture, an ask, a small series).

| outcome | leads to |
| --- | --- |
| the gap does not appear in the namespace | said, and the question stops here: no lab cause to chase |
| it appears and one removed candidate closes it | that candidate is the cause on this rig; the product change is a separate, owner-decided row |
| it appears and no removed candidate closes it | what it is not, measured; what remains named |

## Protocol (pre-registered 2026-12-22, before any counted run, by the session that runs it)

**Rig.** One network namespace on a 4-core cloud container, `lo` at MTU 1 500. The kernel has no `netem`, so the link
is `lab/scripts/link_impair.py --udp 5533:4433 --udp 5534:4434 --udp 5536:4436 --udp 5537:4437 --delay-ms 60
--rate-kbit 50000 --queue-pkts 500`: 120 ms round trip, 50 Mbit/s each way, a 500-datagram tail-drop queue (about one
bandwidth-delay product), one queue for every arm, the arms never at once.

**Arms.** All serve `usb_cine-q8-g8` (64 AV1 frames, 466 786 B; `claude/h3-host-data:lab/host/h3-data/`, lossy-sourced).

* **S**: nginx 1.29.8 built from nginx.org's tarball with `--with-http_v3_module` against the container's OpenSSL
  3.0.13 (the product image's nginx is the same version on another TLS library); the configuration of
  `claude/h3-host-build:lab/host/h3.py` (`http3_stream_buffer_size 4m`, `quic_gso on`), one worker. One GET of the
  series as a fragmented MP4 (472 941 B) on the connection that just served the page.
* **W**: `series-server` at this branch's commit (`claude/release-v0` plus `lab/short-transfer-gap/`), built by
  `lab/short-transfer-gap/build.sh` (`lab-levers,telemetry`, quinn-proto with the lab patch), `--congestion
  cubic-restart`, the initial window left at 12 000 B: the arm measured on the real path. One fill of frames 0-63 on
  a session dialled and ready before the clock starts. **W′**: the same process twice (the A/A).
* **WP**: W with quinn's pacer off (`WTPACS_LAB_NO_PACING=1`; `quinn-proto-0.11.19-lab-no-pacing.patch` makes
  `Pacer::delay` return at once). The pacing candidate removed, nothing else.
* **WB**: W under `--congestion bbr`, the product's default since the real-path run. Informs; decides nothing.

The slow-start exit and acknowledgement handling are not given arms of their own before the reading below, because
on this rig the theory says neither can act: a 467 kB transfer from a 12 000 B window ends inside slow start below
one bandwidth-delay product, so with no loss there is no exit to move; and both arms are acknowledged by the same
Chromium. Each is checked directly instead: the server's controller trace (`WTPACS_CC_TRACE`, `WTPACS_LOSS_TRACE`:
any congestion event in a W fill, any window that stops growing) and Chromium's net log (acknowledgements sent per
session, `MAX_STREAMS` and window updates), in a traced pass after the counted rounds, never in them.

**Client.** `lab/short-transfer-gap/run.mjs`, headless Chromium from Playwright, `--origin-to-force-quic-on` for S;
each check a fresh context on S's page; every arm every round in `lab/order.mjs`'s Williams order; round 0 dropped.
Per check: the time from the ask to the last frame in hand (a frame in hand at its last byte; for S, when the running
byte count passes its `mdat`'s end), and to frame 0. Every frame's SHA-256 against the bundle (W), the whole file's
(S); a check that fails is void and reported.

**Stage 1** (reproduce): W, W′, S, 17 rounds. **Stage 2**, only if stage 1 shows the gap: W, S, WP, WB, 17 rounds.

**The rule.** Per round, X ÷ Y − 1 of the last-frame times; its median over rounds and a 95 % bootstrap interval
(10 000 resamples, seed 1); the floor m = |median of W′ ÷ W − 1| plus the half-width of its interval. *The gap
appears* when S ÷ W − 1's interval lies wholly below −m. *A candidate closes it* when X ÷ W − 1's interval lies wholly
below −m and S ÷ X − 1's interval reaches inside ±m (or above). *Partly* when the first holds and the second does not.

**Predictions** (theory, written before any counted row):

* Stage 1: S ÷ W − 1 between −25 % and −10 % (the real path's −19 to −21 %). A two-check pilot taken before this page
  to see the rig work read 787 against 647 ms (−18 %); it is not a counted row.
* WP closes the gap, or most of it: WP ÷ W − 1 between −20 % and −8 %. Why: quinn paces at 1.25 × window ÷ smoothed
  RTT in every state (`connection/pacing.rs`), so in slow start, where the window doubles each round trip, a round
  can carry only about 1.25 × its mean window, and the pilot's trace grew the window about ×1.7-1.9 a round trip
  instead of ×2; nginx sends each window unpaced. Refuted if WP ÷ W − 1's interval reaches above −m.
* WB: between −20 % and +5 % of W; BBR's start-up paces at 2.89 × its bandwidth estimate. Low confidence.
* Frame 0: the pilot's net log shows W's first packet of every one of the 64 frames' streams before frame 0 ends,
  frame 0 at 511 ms against S's 245. Theory (quinn's source read): a stream enters the send queue at priority 0 when
  wtransport writes its header, and `set_priority` reorders it only once it is sent again, so each frame's first
  packet goes round-robin before the ranks hold. WP and WB should not change it. Reported, decides nothing here.

**Limits, stated before the run.** A userspace relay, not `netem` and not a radio; one Python process carries both
directions, so its timer is the rig's clock ([`../../rig-limits.md`](../../rig-limits.md) §3). Software Chromium on
the same 4 cores as both servers and the relay. Times are quoted only between arms interleaved here, never as the real
path's or a phone's. One series, one size; nothing claimed for transfers past one bandwidth-delay product.

### Addendum, 2026-12-22, before stage 3's first row (same session; written after stages 1 and 2 were read)

Stage 2 left most of the gap (S ÷ WP − 1 about −14 %), and the traced pass's net log (three checks an arm, after the
counted rounds) shows why to try next: every S transfer arrives in five round-trip bursts of 16, 32, 63, 126 and
233 kB, every unpaced W transfer in six, of 10, 22, 45, 92, 177 and 112 kB. Both double each round trip; S's first
flight is larger. No loss in any traced W fill (`WTPACS_LOSS_TRACE` empty). So a third stage, not pre-registered
before stage 1:

* **WI**: W with `--initial-window-bytes 19200` (16 datagrams of 1 200 B), so its first flight carries about S's 16 kB.
* **WIP**: WI with the pacer off as WP.
* Stage 3: W, S, WI, WIP, 17 rounds, the same rule.
* Predictions: WIP finishes in five bursts and ties S, S ÷ WIP − 1 inside −5 % to +5 %; WI between W and WIP,
  WI ÷ W − 1 between −15 % and −5 %. Refuted if WIP keeps S ÷ WIP − 1 below −5 %.

## Results

*Not yet run.*
