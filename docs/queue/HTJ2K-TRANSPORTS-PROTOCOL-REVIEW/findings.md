# HTJ2K-TRANSPORTS-PROTOCOL-REVIEW: findings

Reviewed 2026-12-22 by a session that wrote neither the page nor its row. Page: `claude/htj2k-transports` `ff685faad`,
`docs/transport/evidence/exact-frames-under-loss.md` (PR 603). Line numbers are the page's at that commit. Nothing was run:
this is a protocol review (§Reviews' measurement checks that apply before a first counted run), with an advocate for each
transport (WT, WS, H2, H3) read against the code at `aa8e4958e` and `origin/claude/transport-arms`.

**Verdict: four blockers. Not ready to run; not merged.** HTJ2K-TRANSPORTS-PROTOCOL-FIX and its review are appended.

## Blockers (the run would answer wrongly as written)

**B1 · Check 2 cannot run on the TUN plane (l. 151-152).** It reads "the drop log's mean run length" on a `b` form, but
`lab/scripts/link_impair.py:792-793` refuses `--drop-log` without `--udp`:
`ap.error("--drop-log logs the udp plane's FIFO: --udp, without --fq-codel")`. The page's relay is `--tun` (l. 66).
Fix: owe a TUN-plane drop log in the build list (l. 182-186) with its own mutant, or judge the run length from a
counter the TUN plane has.

**B2 · One seed for every arm in a round can shrink the A/A spread the verdict rests on (l. 160-161).** The relay draws
every loss, both ways, from one `random.Random(args.seed)` (`link_impair.py:804`) in packet-arrival order. *Theory:* WT and
WT′ send the same packet pattern, so with the same seed they meet close to the same drops; TCP and the fetch arms do not.
`aa_rule.py` takes its spread from the WT′/WT ratios (`aa_rule.py:44-48`, `:82`), so an A/A pair made similar by the
draw rather than by the system grants "tie" and "worse/better" too easily against every other arm. The page also does not
say the relay restarts each visit, which "the same loss draw sequence" needs. Fix: a relay per visit seeded by (round,
slot), common to nothing; or keep common seeds and show in the pilot that WT and WT′ drop different packets, with a
mutant (identical seeds and identical drop lists).

**B3 · `VOID` past 3× the pilot median censors the slow visits the page exists to find (l. 169-170).** A visit that stalls
(a burst taking a retransmission too, an RTO on the TCP arms: the very mechanism of l. 136) is dropped from the rows
instead of counted against its arm, and "the form's pilot median" does not say whose. This biases G and J toward a tie,
which is outcome B. Fix: a timed-out visit is kept and ranked slowest for its arm (the paired ratio taken at the timeout as
a lower bound), never `VOID`; `VOID` keeps only machine faults (guard p99, busy core, crash, a failed check).

**B4 · Outcome B states more than the H3 arm can show (l. 16, 19-20).** B reads "a standard server does as well", but the
H3 arm is not a standard server: it is a quinn `GET` path inside this server, on quinn's BBRv1 (l. 97), and stock nginx
over HTTP/3 is excluded (l. 33, 97). B reached through H3 alone says that HTTP/3 `GET` with this server's controller ties,
not that a stock server does; B through H2 holds only with kernel `bbr` and `tcp_notsent_lowat` 16 kB set where it is
deployed. Fix: split B into B-H2 (a stock server, with the two settings named as its conditions) and B-H3 (an HTTP/3 GET
path we would still run), and say what each leads to.

## Minor (fix with the blockers; none changes a verdict alone)

* **m1 · WS's J band contradicts the code (l. 137, 99-101).** `WsWriter::send_frame` feeds a whole 2.15 MB frame in 64 kB
  messages and flushes before returning (`server/src/transport/websocket.rs:54-61`), and asks are read only between frames.
  An ask at frame 4's last byte waits for most of frame 5. *Theory:* J ≈ WT's + ~0.8 s, ×~1.8, outside ×0.9-1.3. WS decides
  nothing (l. 176); rewrite its row and the `notsent_lowat` rationale.
* **m2 · The build owes more than l. 182-186 lists.** `origin/claude/transport-arms`' fetch carrier asks the server's GET
  path by frame index (`lab_get.rs:58-63`): nginx needs one file of stored frames, a client index of byte offsets and a
  `Range` carrier; the H3 path needs `Range` for "the first byte not received"; check 1's banner must report the GET
  endpoint's controller.
* **m3 · How kernel `bbr` becomes the server namespace's default is not named (l. 148).** nginx cannot set it per socket.
  This review's container wrote `bbr` to `tcp_congestion_control` inside `unshare -rn` (2026-12-22, available: reno bbr
  cubic); the earlier container could not (`stacks.md` §5.7). Name the step and make it the pilot's first check.
* **m4 · The refutation clause contradicts a band (l. 140-141 against l. 136).** "WT faster on G by more than ×0.9 on a
  `b` form, which no line above predicts" — H2's G band on `b3-150` is ×1.0-1.4, which predicts exactly that.
* **m5 · JF (the fill after a jump) informs only (l. 119), but B says the HTTP arm "does as well".** An aborted fill's
  in-flight bytes are resent; an HTTP arm can tie F, J and G and still finish the series later after a jump. Report JF
  beside each B, or require JF not slower for B.
* **m6 · Labels (l. 174).** `aa_rule.py` prints `worse/better/tie/not conclusive/undecided` (`:85`), not
  "faster/slower/tie/unresolved"; its tie uses run 1's A/A spread (`:82`). Use the script's words.
* **m7 · Loss applies both ways on `--tun` (`link_impair.py:292`, `:670-671`)**: ACKs, asks, GETs and handshakes are
  dropped too. Say "each way" and whether check 2's tally is per direction.
* **m8 · `stacks.md` §6.6 is not on this branch (l. 96, 156).** It is on `origin/claude/transport-design` (not in
  `claude/release-v0`), where the figures stand: H3-fill 0.525-0.548, H2-fill 0.501-0.682. Pin the branch and commit.

## Verified, no finding

* Liu et al. (arXiv 2409.16267v3, HTML read 2026-12-22): all six quoted sentences found verbatim; settings as stated.
* Sander, Kunze, Wehrle (TMA 2022): **not re-read** — the authors' host returned 503 on 2026-12-22; the quotes stand
  unchecked by this review.
* GE arithmetic: `--ge-p`/`--ge-r` are percent (`link_impair.py:759-760`, `/100` at `:300`); 0.2525/25.2525 = 1.000 %,
  0.7732/25.7732 = 3.000 %, bursts 1/0.25 = 4 packets (derived). `--queue-ms`, `--self-timing`, `--seed` exist.
* `lab/order.mjs:13` mirrors rows for odd n: 10 rows for 5 arms, as "ten rounds a period" needs.
* `aa_rule.py --confirm --bar` exist (`:99-100`). G99 as the second largest of 150 (nearest rank) holds.
* Arms at their best: **WT** (one uni stream a frame, asks ranked above the fill, `server/src/transport/link.rs:133`,
  `:203-219`), **H3** (fill shape, same `TransportTuning`; the frame-shape limit named at l. 197-199), **H2** as specified
  (given m2, m3), **WS** as it ships (m1 is its prediction, not its setup).

## For the owner, in plain words

The test plan is sound in what it asks, but four things would make its answer wrong. A check on burst losses uses a log the
relay cannot write in this mode. Giving every contender the same random losses can make our own test-against-itself look
steadier than it is, so ties and wins would be called too easily. Visits that stall badly would be thrown away rather than
counted, which hides exactly the stalls the test is looking for. And "an ordinary server does as well" would be claimed
even when the contender that tied was an HTTP/3 path inside our own server. Each is a small edit to the page; the fix row
makes them, a second review checks them, and only then does the run start.
