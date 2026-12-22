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

### Stage 4, a cold S, pre-registered 2026-12-22 before its first row (a later session, after the blind review)

The review found S's 16 kB first flight to be its connection warmed by the page, not nginx's setting. *Source read*,
nginx 1.29.8, `src/event/quic/ngx_event_quic.c:315-317`, verbatim:

```
    qc->congestion.window = ngx_min(10 * NGX_QUIC_MIN_INITIAL_SIZE,
                                    ngx_max(2 * NGX_QUIC_MIN_INITIAL_SIZE,
                                            14720));
```

with `NGX_QUIC_MIN_INITIAL_SIZE` 1200: 12 000 B, W's own start. `ngx_event_quic_ack.c:388-397` grows it only when the
sender is not idle (`if (cg->idle) { ... goto done; }`, then `cg->window += f->plen`).

* **S0**: S's GET as the **first request of a fresh connection**: each check a fresh context whose page comes from
  another origin (the same nginx on TCP 4439, a server block with no `Alt-Svc`), then the MP4 fetched from S's origin
  over QUIC. Chromium opened no QUIC connection for a `preconnect` here (two pilot checks), so the handshake is in the
  fetch: S0's clock starts at the handshake's end (Resource Timing's `connectEnd`, the server sending `Timing-Allow-Origin`),
  as W's starts with its session ready; the handshake is recorded beside it. A check whose `connectEnd − connectStart`
  is 0 (a reused connection) is void. Mutant: pointing S0's page at S's origin voided it ("not a fresh connection").
* Arms: W, S, S0, WP, WIP, the binaries and settings of stages 2 and 3 (WIP: 19 200 B, unpaced), the page's rig rebuilt
  in a new container (nginx 1.29.8 from nginx.org on OpenSSL 3.0.13, the relay at 60 ms each way, 50 Mbit/s, 500 datagrams).
  **21 rounds** (five arms: a Williams period of 10, so 20 counted after round 0); the same rule and `read.py`. Then a
  traced pass, three checks each of S and S0 with Chromium's net log, after the counted rounds, read by `bursts.py`.
* **Pilot, not counted**, taken before this section to see the arm work: three cold checks finished 745-754 ms after
  the handshake (124 ms), frame 0 at 244; the cold connection's net log arrived in bursts of 12, 23, 49, 98, 184 kB and a
  tail. The predictions below are therefore not blind.
* **Predictions** (theory, the source above with the pilot): S0's first flight about 12 kB, so six round trips as W's;
  **S0 ties WP**, S0 ÷ WP − 1 inside ±3 %; S0 ÷ W − 1 between −8 % and −2 %; WIP ÷ S0 − 1 between −20 % and −10 %;
  S0's frame 0 within 10 ms of S's. Refuted: S0 ÷ WP − 1's interval wholly outside ±3 %, or S0 ÷ W − 1's wholly
  below −10 % (a cold nginx still well ahead of W).
* What it decides: what W loses against a **cold** nginx (S0 ÷ W − 1), and so how much of the gap is our server's;
  the verdict and the plain words are corrected in place on it.

## Results (2026-12-22, **measured** unless labelled)

The protocol above was pushed at `6d2538a4a`, stage 3's addendum at `64db478f5`, stage 4's section at `19b26a075`, each
before its first counted row.
The W arms ran the binary `lab/short-transfer-gap/build.sh` made from `dee89ed29` (the server's code is
`claude/release-v0`'s `aa8e4958e`); stage 4's, in a new container, from `3f531a58c` (the same server code), nginx
rebuilt from the same tarball, a new self-signed certificate. Rows: [`lab/short-transfer-gap/rows/`](../../../lab/short-transfer-gap/rows/),
read by `read.py`; 16 rounds each after round 0 in stages 1-3, 20 in stage 4; no void check in stages 1-3, one in
stage 4 (S0, round 19: the page found no Resource Timing entry for the GET; its transfer completed). Medians of the time from the ask to
the last frame in hand, ms; X ÷ Y − 1 with its 95 % interval.

| stage | arms (median ms) | the rule's statistics |
| --- | --- | --- |
| 1 | W 788, W′ 788, S 648 | S ÷ W − 1 **−17.9 % [−18.0, −17.7]**; W′ ÷ W − 1 +0.2 % [−0.2, +0.4], so m = 0.5 % |
| 2 | W 788, S 648, WP 750, WB 466 | WP ÷ W − 1 **−4.8 % [−4.9, −4.6]**; S ÷ WP − 1 −13.6 % [−13.7, −13.5]; WB ÷ W − 1 −41.1 % [−50.9, −33.7] |
| 3 | W 790, S 648, WI 712, WIP 642 | WI ÷ W − 1 **−9.9 % [−10.1, −9.6]**; WIP ÷ W − 1 −18.7 % [−18.9, −18.7]; S ÷ WIP − 1 **+1.1 % [+1.0, +1.1]** |
| 4 | W 789, S 647, S0 746, WP 749, WIP 641 | S0 ÷ W − 1 **−5.4 % [−5.7, −5.2]**; S0 ÷ WP − 1 **−0.5 % [−0.5, −0.3]**; S ÷ S0 − 1 −13.2 % [−13.3, −13.2]; WIP ÷ S0 − 1 −14.0 % [−14.1, −14.0]; S ÷ W − 1 −17.9 % [−18.1, −17.8]; WP ÷ W − 1 −5.0 % [−5.2, −4.9] |

* **The gap appears** in the namespace, at the real path's size, not its shape: −17.9 % against −18.8 % and −20.8 %
  there, but here W's frame 0 trails S's by 266 ms where the real path's tied (*Frame 0* below), and stage 4 shows the
  size made mostly by S's connection warmed by its page.
* **Against a cold nginx the gap is pacing** (stage 4): S0, the GET on a fresh connection timed from its handshake's
  end (124 ms), finished 5.4 % sooner than W and tied WP (−0.5 %, inside stage 1's floor m = 0.5 %: by the rule, the
  pacer closes it). Every prediction of stage 4 held. Its net log (`rows/traced/bursts-cold.txt`, three checks) arrives
  in six round-trip bursts, 12, 23, 49, 98, 184 kB and 105 kB over the last, as unpaced W's 10, 22, 45, 92, 177 and 112.
  Of the 142 ms between W and the warm S, 43 are our pacer and 99 the page's warming of S's connection (*derived*,
  differences of stage 4's medians).
* **Pacing is part of the gap to the warm S, not all**: WP closes 38 of the 140 ms (by the rule, *partly*). The prediction (−20 % to
  −8 %) is refuted.
* **A larger first window with no pacer beats both nginx arms**: WIP is 1.1 % ahead of the page-warmed S and 14.0 %
  ahead of the cold S0; WI alone closes 78 ms of W's time. *Corrected 2026-12-22 (stage 4)*: this was read as W given
  nginx's setting; it is W given a start larger than nginx's own 12 000 B. Stage 3 was added after stages 1 and 2 were
  read (its addendum), so it is a test of a reading, not of a prediction made blind.
* **The slow-start exit is not it**: no congestion event in any traced W or WP fill, and the relay dropped or
  overflowed nothing in any stage (its tally: 0 lost, 0 overflowed on every port).
* **Acknowledgement handling is not it, as far as the client shows**: Chromium sent 77 acknowledgements over each S
  transfer and 81-85 over each W one (net log), and every arm's bytes arrive doubling each round trip.
* **The mechanism, from the traced pass's net log** (`rows/traced/bursts.txt`, three checks an arm): S's MP4 arrives in
  five round-trip bursts, 16, 32, 63, 126 and 233 kB; unpaced W's in six, 10, 22, 45, 92, 177 and 112 kB. Both double;
  S starts from 16 kB and W from 10 kB (*derived*: 12 000 B of window less the packets' and 64 streams' framing),
  so W needs a sixth round trip for its last 112 kB. Paced, W spreads each round over the next, and the bursts merge.
  *Corrected 2026-12-22*: S's 16 kB follows its page on the same connection (that session's earlier bursts, 3, 11 and
  4 kB; how nginx's window grew from them is *derived*, its debug log not read); nginx's own start is 12 000 B (*source
  read*, stage 4's section), and a cold S0 starts at 12 kB and takes six round trips, as W does.
* **WB** (`--congestion bbr`, the product's default) finished in 466 ms, 39 % ahead of S. *Source read*: quinn's
  `BbrConfig` starts at 200 × 1 200 = 240 000 B (`congestion/bbr/mod.rs`, `K_MAX_INITIAL_CONGESTION_WINDOW`), so half
  the series leaves in the first flight; the arm informs and decides nothing.
* **Frame 0** (informs): W's first frame took 511 ms against S's 245 in every stage, and the cold S0's 244 (stage 4):
  the warm-up does not move nginx's frame 0 here. The prediction that WP and WB would not change W's is refuted for
  WB (168 ms, ahead of S) and nearly for WP (490 ms, 21 ms sooner); WI took 435 and WIP 373 (stage 3). The net log
  shows the first packet of every one of the 64 frames' streams before frame 0 ends. *Theory, from quinn's source*:
  a stream joins the send queue at priority 0 when wtransport writes its header, and the server's `set_priority`
  acts only once that entry is sent, so each frame's first packet goes round-robin before the ranks hold. On the
  real path W's frame 0 tied S's (243 / 246 ms), so either that build did not do this or the path hid it; not tested
  here. Since S0's frame 0 equals S's, the real path's tie says nothing on whether nginx's connection was warm there.

**Verdict, with its scope.** On this rig (one namespace, the userspace relay at 120 ms and 50 Mbit/s with no loss,
headless Chromium, the 467 kB AV1 series), against a **cold** nginx our server's cost is **quinn's pacer, measured**:
S0 ÷ W − 1 −5.4 %, and with the pacer off W ties S0 (−0.5 %). Both start at 12 000 B and need six round trips. The
rest of the gap the first stages measured, 13.2 % of S0's time, is nginx's connection warmed by the page it served
first, which a WebTransport session dialled for its series does not have. *Corrected 2026-12-22 (stage 4, after the
blind review)*: this verdict first read the gap as two costs of our server, a first flight of 10 kB against nginx's
16 kB and the pacer; the 16 kB is the warm connection's, not nginx's setting. A start above 12 000 B with no pacer
(WIP) beats both nginx arms; that is a setting nginx does not use, not a cost of ours. Not shown: that the real path's
gap has this cause (its frame-0 tie decides nothing on a warm start, since S0's frame 0 equals S's here; whether its
S was warm is not measured), or anything at another size, path or loss.

**Where the host saturates.** Load average 0.3-0.5 on 4 cores through every stage; the fastest arm's last round
(233 kB) crosses the 50 Mbit/s link in about 37 ms (*derived*); relay sojourn p99 17-19 ms for the unpaced arms,
3 ms for the paced; nothing claimed above 50 Mbit/s. Stage 4: load average 0.3-0.7; the relay lost and overflowed
nothing on any port, sojourn p99 at most 20 ms.

**Instrument note.** A first stage 2 ran with the pacing patch silently not applied (`git apply` skips a git-style
patch inside a work tree): WP tied W, 0.0 % [−0.3, +0.5]. Found by checking the built source for the patch; its rows
are kept as `stage2-pacer-not-patched-2026-12-22.jsonl`, read as two W arms; `build.sh` now fails when the patch is
missing; stage 2 was rerun whole.

**What it means for the owner.** Against an ordinary HTTP/3 server meeting a client for the first time, our server
is about 5 % slower on half a megabyte (40 ms here), and all of that is that our sending is spread evenly over time
(paced); with that off we tie it. Both servers start with the same 12 kB window and double it every round trip. The
larger gap seen first, 18 %, was nginx sending the series on a connection the page had already warmed up; a browser
loading a page and then its images from the same server gets that for free. *Corrected 2026-12-22*: this paragraph
first said we start with 10 kB where nginx starts with 16 kB; nginx starts with 12 kB, the same as ours. Changing the
start (the owner's open question T2) or pacing (inside quinn) is a separate decision: pacing protects shallow-buffered
links (*theory*), which this rig, with a 500-packet queue and no loss, does not test. Under BBR, the current default,
our server already beats the warm nginx here by 39 %, because quinn's BBR starts with a 240 kB window.
