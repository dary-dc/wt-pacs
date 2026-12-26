# On a computer, does a native QUIC client receive faster than Chrome where Chrome reads one datagram a call?

Pre-registered 2026-12-25 by the measuring session, before the first counted run; the commit that adds this section is
the one the result cites. The question comes from
[`native-quic-on-wifi.md`](https://github.com/dary-dc/wt-pacs/blob/claude/wireless-computer-quic/docs/native/evidence/native-quic-on-wifi.md)
§3.2 c and §7 (on `claude/wireless-computer-quic`); the method is [`../quic.md`](../quic.md) §6 N1's, carried to three
systems.

## 1 · The decision

| outcome | leads to |
| --- | --- |
| on Windows or macOS, where Chrome reads one datagram a call, a quinn client at its best has a loopback receive ceiling more than 5 % above Chrome's **and** Chrome's is under 1 Gbit/s (125 × 10⁶ B/s) | a computer case for the native part on that system, sized next by the app's link (the hop into the page, which this page does not measure) |
| neither holds on either system | computers stay with the browser's QUIC |

Linux is the control: Chrome batches there (`recvmmsg`), so the gap on Linux is the stack's, not batching's.

The loss cell decides a second, smaller question: whether N1's "Chromium 5–9 % slower under 2 % loss" is the receivers'
ACK rate (the server asking the quinn client for one ACK in 10, as Chromium does on its own, closes the gap) or not.

## 2 · Predictions (*theory*, from §3.2 c of the source page)

* **P1.** Chrome's client CPU per 10⁶ B (every process) is higher on Windows and macOS than on Linux, and the quinn
  arm's lower than Chrome's on every system (Linux, N1: 2.1 against 6.4–12.4 ms).
* **P2.** On every runner Chrome's loopback ceiling is above 125 × 10⁶ B/s: a cloud runner's core is fast enough that
  one datagram a call still clears a gigabit. **Refuted** on a system where it is under 125 × 10⁶ B/s.
* **P3.** On macOS, `fast-apple-datapath` lowers the quinn arm's CPU per 10⁶ B by a third or more.
* **P4.** On the Linux loss cell, the quinn arm with one ACK in 10 is within 3 % of Chrome's fill time, and the arm at
  quinn's default (one ACK in 2) keeps N1's gap (Chrome ≥ 1.05 of it). **Refuted** if the gap stays with one ACK in 10:
  the cause is then not the ACK rate.

## 3 · Fixtures

* **Runners:** GitHub's `ubuntu-24.04`, `windows-latest`, `macos-latest`, one job each; every arm of a system on the
  same runner, in the same job. **No time is compared across runners.** A runner's cores are a cloud machine's, not a
  laptop's on battery: a ceiling here is the runner's.
* **Server:** `series-server` from this branch's tree, `lab-levers` build, the release's stream shape (one ranked uni
  stream a frame; the shared stream N1 read is removed, [`../../adr/stream-shape.md`](../../adr/stream-shape.md)), the
  product's controller (`bbr`) on loopback;
  N1's `cubic-restart` on the loss cell, so it repeats N1's form. On macOS and Windows its Linux-only calls are replaced
  for the job alone by `lab/recv-cost/portable_build.py` (the disk reads become plain positioned reads; nothing on the
  send path changes). `--peer-ack-every 10` asks a peer that supports ACK frequency for one ACK every 10 ack-eliciting
  packets (quinn does; Chromium does not advertise `min_ack_delay`, so Chrome's arm is untouched by it).
* **Reading:** both clients read every uni stream the server opens, as the product's `session.ts` does.
* **Series:** N1's: 800 × 250 000 B and 800 × 32 000 B of random bytes, packed, SHA-256 of each frame written when made;
  every frame of every fill checked after the clock stops.
* **Arms:**
  * `chrome`: the runner's installed Chrome, headed (under `xvfb-run` on Linux), with no flag but a fresh
    `--user-data-dir`, `--no-first-run` and `--no-default-browser-check`. The page runs the product's own transport,
    `client/transport/ts/dist/session.js`, in a dedicated worker as the product's downloader does: `TransportSession.connect`
    with the downloader's options (8 wire buffers, a 5 s dial deadline, the whole series as the opening fill); each frame
    is copied out and its wire buffer released. CPU: every process of the browser's tree.
  * `quinn`: `lab/recv-cost`'s client on web-transport-quinn 0.13.2 (its own quinn from crates.io), at its best: stream
    receive window 16 MiB (above every cell's BDP), the connection's unlimited, quinn-udp's batching (GRO on Linux, URO on
    Windows), printed per fill; the server at `--peer-ack-every 10`. The same opening fill in the URL, each frame kept.
  * `quinn-apple` (macOS): the same, built with quinn-udp's `fast-apple-datapath`.
  * `quinn-ack2` (Linux): the quinn arm with the server at its default (no ACK_FREQUENCY sent: quinn's one ACK in 2).
* **Cells:** `loop-250k` and `loop-32k` on every system; on Linux `r20-loss2` and `r50-loss2`: N1's relay
  (`lab/scripts/link_impair.py`, 20 ms each way, a 200-packet queue, 2 % iid loss seeded by the round) at 20 and
  50 Mbit/s on the 32 KB series.
* **Order and counts:** 7 rounds; inside each (cell, round) the arms in `lab/scripts/order.py`'s Williams order for that
  round (the round is the seed). Linux pins as N1: server core 0, client cores 1–2, relay core 3; macOS and Windows do not
  pin.
* **Clock and CPU:** the clock starts before the dial and stops when the last frame is whole; CPU is the client's process
  tree's user + system time (psutil) over the same span, sampled by the driver at the client's start and end marks; the
  server's over the same span tells where the runner saturates.

**Addendum, 2026-12-26, before the rerun's first counted fill (the fixing session).** The review found every slow quinn
fill of §5.1 at `--peer-ack-every 10`, and Chrome's arm run against a server with that flag on. The rerun changes the
arms only; §1, §2 and §4 stand as written, "quinn at its best" now meaning quinn against the server at its default.

* **Arms.** `chrome`, `quinn` and (macOS) `quinn-apple` all run against the server at its default: no
  `--peer-ack-every`, so no ACK_FREQUENCY is sent (quinn's one ACK in 2). Linux keeps one named extra arm,
  `quinn-ack10`, the quinn client with the server at `--peer-ack-every 10`, so the stalls' tie to the ACK rate is tested
  on both rates on one runner. The arm called `quinn-ack2` in §5 is the new `quinn`.
* **Systems.** Linux and macOS, one job each, as before. Windows is not rerun: its quinn arm was server-bound (0.95 of a
  core) and the default rate costs the server more, so a rerun cannot move its verdict.
* **Cells, rounds, order:** as above (Linux's four cells, macOS's two; 7 rounds; Williams order seeded by the round).
* **Stall** (counted, not dropped): a fill whose `10⁶ B/s` is under a third of its arm's median in that cell. Counted per
  (system, cell, arm), so per ACK rate.
* **Reading the decision.** §4's rule on macOS with the new `quinn` and `quinn-apple`. If Chrome's median moves against
  §5.1's 106, the rerun's figure is the one the rule reads; the flag's effect on Chrome is the difference, measured.
* **Predictions** (*theory*). R1: no stall in any arm at the server's default; on Linux `quinn-ack10` stalls again in
  at least one fill of 14 (refuted if it does not: then the stalls are not tied to the rate). R2: Chrome's medians move
  under 10 % from §5 on each system (refuted if more: the flag reached Chrome).

## 4 · Metrics and rule

* **CPU per 10⁶ B** = client CPU ms ÷ (frames × frame size ÷ 10⁶), median and range of 7.
* **Ceiling** = frames × frame size ÷ fill time, 10⁶ B/s, median of 7, on `loop-250k`. A ceiling is the client's only
  where the server is under 0.9 of a core over the fill and the client's tree is not at the runner's core count; else
  the cell says "the server binds" and claims a lower bound on the client.
* **Rule:** §1's first row on a system where the quinn arm's (or `quinn-apple`'s) median ceiling > 1.05 × Chrome's, the
  quinn arm's ceiling is not server-bound below it, and Chrome's < 125 × 10⁶ B/s. Loss cell: P4 read on the median ratio
  of each round's Chrome fill time to the arm's.
* Misses are reported (a fill that times out or is not exact is a row with its error, never dropped).

## 5 · Results (measured 2026-12-25)

**Runs.** The protocol's commit is `19cc754d8`; the pilots before the counted runs are not counted. Linux and macOS: run
51851351102 at `1ea78a882`. Windows: run 51852143824 at `9072a2d51`, alone. The Windows job of the first run stopped at
the packer, and the commits between change only `portable_build.py`'s Windows swaps and the workflow's matrix. Rows:
[`lab/recv-cost/rows/`](../../../lab/recv-cost/rows/), one file per system; the tables below are `run.py summary`'s.
**7 of 7 fills in every (system, cell, arm): 154 fills, 123 200 of 123 200 frames exact, no miss.** On Windows the job's summary
step failed after the rounds, printing `⁶` to a cp1252 console; the rows were whole, and the summary was run on them
with `PYTHONIOENCODING=utf-8`.

**Fixtures as found.** Chrome 158 on `ubuntu-24.04` and 159 on `macos-latest` (arm64, 3 cores) and `windows-latest`
(read from the page's user agent). The quinn client's socket buffer was 2 MiB on Linux, 6 MiB on macOS and 8 MiB on
Windows. quinn-udp's GRO on Linux and URO on Windows: 64 segments a call. On macOS: 1, with `fast-apple-datapath` on and
off. The server sends one datagram a `sendmsg` on macOS, so every arm there shares a per-datagram send path.

### 5.1 Loopback, client CPU per 10⁶ B and ceiling (`loop-250k`; median [min–max] of 7)

*Corrected 2026-12-26:* the quinn arm at its best on Linux is `quinn-ack2`, the server at its default, not `quinn (one ACK
in 10)`; macOS ran only one-in-10 arms. §5.4 reruns both systems with every arm against the server at its default.

| system | arm | client ms per 10⁶ B | ceiling, 10⁶ B/s | client cores | server cores | Chrome's network service, ms per 10⁶ B |
| --- | --- | --: | --: | --: | --: | --: |
| Linux | chrome | 8.00 [7.70–8.65] | 162 [152–181] | 1.37 | 0.66 | 5.05 [3.95–5.25] |
| Linux | quinn (one ACK in 10) | 1.75 [1.70–1.80] | 395 [100–418] | 0.71 | 0.54 | — |
| Linux | quinn-ack2 (one in 2) | 2.10 [2.05–2.15] | 443 [437–458] | 0.94 | 0.79 | — |
| macOS | chrome | 11.70 [9.09–17.70] | **106** [80–162] | 1.39 | 0.84 | 6.27 [4.77–8.27] |
| macOS | quinn | 5.80 [4.45–9.27] | **124** [5–146] | 0.72 | 0.78 | — |
| macOS | quinn-apple | 4.96 [3.54–7.00] | 120 [42–187] | 0.66 | 0.84 | — |
| Windows | chrome | 7.50 [6.80–8.59] | **168** [145–179] | 1.26 | 0.73 | 4.84 [4.61–5.16] |
| Windows | quinn | 4.45 [3.28–5.16] | 234 [146–310] | 1.00 | **0.95** | — |

On 32 KB frames (`loop-32k`, 25.6 × 10⁶ B, the dial a larger share of the clock), Chrome spends 20.70 (Linux), 26.47
(macOS) and 17.09 (Windows) ms per 10⁶ B, and the quinn arm 1.95, 7.82 and 6.71. Rows' `summary` has the rest.

**Also seen, not asked: Chrome on Linux makes the server send every byte twice.** On `loop-250k` the server sent a median
280 375 packets for Chrome's 141 000, 140 080 of them declared lost, with 1 792 congestion events: **2.0× sent for each
byte needed**. To the quinn arms it sent 1.00×, with none lost. It was 1.00× for Chrome on Linux at 32 KB, and on Windows.
On macOS Chrome lost 966 and 11 packets in two of 7 fills (≤ 1.01×). The cause is not separated. *Theory*: Chrome's
socket overflows while its IO thread is busy, and `bbr`, a BBRv1 port, does not slow for loss.

### 5.2 The loss cells, Linux (N1's relay, `cubic-restart`; fill time median of 7)

| cell | chrome | quinn, one ACK in 10 | quinn-ack2, one in 2 | Chrome ÷ quinn | Chrome ÷ quinn-ack2 |
| --- | --: | --: | --: | --: | --: |
| 20 Mbit/s, 2 % | 92.1 s | 102.8 s | 87.1 s | 0.917 [0.875–0.958], 0/7 slower | **1.090** [1.022–1.103], 7/7 |
| 50 Mbit/s, 2 % | 89.7 s | 99.6 s | 86.1 s | 0.912 [0.888–0.951], 0/7 | **1.055** [1.013–1.093], 7/7 |

Every arm lost the same ~377 packets a fill. The quinn client sent 9 350 ACKs a fill at one in 2 and 3 100 at one in
10. Both cells are loss-bound at about 2.3 Mbit/s whatever the link's rate, so the 20 and 50 Mbit/s rows are one
condition, twice. Under 2 % loss, CPU per byte here is time, not bytes (25 to 160 ms per 10⁶ B at ≤ 0.05 cores).

### 5.3 Predictions

* **P1 refuted for Windows, holds for macOS.** Chrome's CPU per 10⁶ B is 7.50 on Windows, against 8.00 on Linux,
  and 11.70 on macOS; quinn is below Chrome on every system (1.7–4.6× less).
* **P2 refuted on macOS.** Chrome's ceiling there is 106 × 10⁶ B/s (0.85 Gbit/s), with the server at 0.84 of a core.
  On Linux and Windows it is above 125.
* **P3 refuted.** `fast-apple-datapath` lowers quinn's CPU per 10⁶ B by 14 % (5.80 → 4.96) and 12 % at 32 KB, not by a
  third, and its ceiling is 120 against 124.
* **P4 refuted in size, its cause confirmed.** N1's gap is the ACK rate. At quinn's default of one ACK in 2, Chrome is
  1.055–1.090× slower (N1: 1.054–1.089). Asked for one in 10, quinn becomes the slower: Chrome's time is 0.91–0.92 of
  its own. The prediction was within 3 %.

### 5.4 Rerun, 2026-12-26: every arm against the server at its default

**Run.** The §3 addendum was pushed at `4911eb3c2` (committed 06:19:07 UTC); the counted run is 51908358469 at `8e7988e95`, Linux
and macOS, its first fill ending 06:22:45 UTC. Rows: `lab/recv-cost/rows/{linux,darwin}-8e7988e95-counted-yes.jsonl`, the tables
`run.py summary`'s. **7 of 7 fills in every (system, cell, arm): 126 fills, 100 800 of 100 800 frames exact, no miss.**
Chrome 158 on `ubuntu-24.04` and 159 on `macos-latest` (arm64, 3 cores), as before. Every row's `server_flags` is empty but
`quinn-ack10`'s (`--peer-ack-every 10`) and the loss cells' `--congestion cubic-restart`.

`loop-250k`, median [min–max] of 7 (*measured*); **bold** is the quinn arm at its best on that system:

| system | arm | client ms per 10⁶ B | ceiling, 10⁶ B/s | client cores | server cores | Chrome ÷ arm, fill time by round | stalls |
| --- | --- | --: | --: | --: | --: | --: | --: |
| Linux | chrome | 8.00 [7.50–9.20] | 189 [142–192] | 1.44 | 0.67 | — | 0 |
| Linux | **quinn** (one ACK in 2) | 2.20 [2.15–2.20] | **430** [427–450] | 0.94 | 0.80 | 2.28 [2.23–3.01], 7/7 | 0 |
| Linux | quinn-ack10 | 1.85 [1.75–1.90] | 393 [79–404] | 0.71 | 0.57 | 2.05 [0.55–2.73], 5/7 | 1 |
| macOS | chrome | 12.49 [10.69–13.06] | **99** [71–132] | 1.24 | 0.76 | — | 0 |
| macOS | quinn | 6.80 [6.14–7.49] | 143 [116–163] | 0.99 | **1.06** | 1.44 [0.98–2.31], 6/7 | 0 |
| macOS | **quinn-apple** | 5.77 [4.97–6.79] | **152** [130–187] | 0.88 | **1.05** | 1.57 [1.12–2.14], 7/7 | 0 |

`loop-32k` (ceiling, 10⁶ B/s; stalls): Linux chrome 56, quinn 119, quinn-ack10 100 (2 stalls: 13 and 25); macOS chrome
61, quinn 100, quinn-apple 108, no stall. The loss cells (fill time, median of 7): 20 Mbit/s chrome 94.0 s, quinn 86.8 s,
quinn-ack10 103.6 s; Chrome ÷ quinn 1.071 [1.058–1.091] 7/7 slower, Chrome ÷ quinn-ack10 0.905 [0.896–0.914] 0/7.
50 Mbit/s: 89.4, 84.6, 98.2 s; 1.067 [1.043–1.132] 7/7 and 0.923 [0.884–0.966] 0/7. §5.2's reading of the ACK rate repeats.

**The server binds on macOS's quinn arms** (1.05–1.06 of a core, every fill 0.86–1.20): by §4 their ceilings are lower
bounds on the client. At quinn's default the server takes three times the ACKs it did at one in 10 (§5.2's 9 350 against
3 100), so it spends more per byte sent (*theory* for the cause; the cores are measured). The runner is not
full: client and server together are about 2 of its 3 cores.

**Stalls** (a fill under a third of its arm's median, §3 addendum). *Measured*, both runs' loopback fills: **0 of 56** with
the server at its default (Linux `quinn-ack2` 14, the rerun's Linux `quinn` 14, macOS `quinn` and `quinn-apple` 28), and
**7 of 56** at one ACK in 10 (§5.1's Linux 2, macOS `quinn` 2, `quinn-apple` 0; the rerun's `quinn-ack10` 3). Chrome: 0 of
56 (Linux and macOS, both runs). *Derived*: one-sided Fisher exact, p = 0.006. Under this rule §5.1 holds 4 stalls
(Linux `loop-250k` round 4 and `loop-32k` round 2, macOS `quinn` rounds 2 and 6), not the review's seven slow fills: it
also counted `quinn-apple`'s 54, 42 and 32 (medians 120 and 81) and Linux `loop-32k` round 1's 36.5. The association is now on both rates on one runner and in two runs; the cause is still not separated (*theory*, the review's:
`bbr`'s bandwidth estimate falls when ACKs come ten packets at a time).

**Predictions of the addendum.**

* **R1 holds.** No stall at the server's default on either system; `quinn-ack10` stalls in 3 of 14 Linux loopback fills.
* **R2 holds on macOS and on Linux's other cells, refuted on Linux `loop-250k`.** Chrome's median ceiling moved 106 → 99
  (−7 %) on macOS and 57 → 56 at `loop-32k` on Linux, and its loss-cell times by under 3 %; on Linux `loop-250k` it moved
  162 → 189 (+17 %), its range 152–181 then and 142–192 now. That is two runners, which §3 does not compare, and that cell
  is the one where Chrome overflows (the server sent 1.91× for each byte needed at the default, 2.0× with the flag), so
  the flag's effect on Chrome is not separated from the runner's there. *Sourced* (the review's QUICHE line): Chromium
  sends `min_ack_delay` only when something sets it. On no system does the move cross the 125 × 10⁶ B/s bar.

### 5.5 The flag under `cubic-restart`, the default controller since PR 959 (2026-12-26)

§5.1 to §5.4 ran the server's loopback cells under `bbr`. Under `cubic-restart` a quinn client receiving 8 MiB on loopback
already ACKs less often than one in 10 packets (about one in 74 measured: 80–81 ACKs for 5 921 datagrams received, 3
rounds interleaved; first written "about once in 10", corrected 2026-12-27; raw rows: the `acks.tsv`
that `claude/work-ledger` `e4ebd3624` adds), so `--peer-ack-every 10` changes almost nothing there (*measured*, the
server's `client_acks_over_8_mib`, one 4-core cloud container, debug build, loopback only, 2026-12-26): client ACKs at its default
1 145–1 744 under `bbr` and 68–99 under `cubic-restart`; at `--peer-ack-every 10`, 73–93 under either (6 rounds, the two
trees interleaved, plus 3 runs under `bbr`: 1 251–1 702 against 89–92). *Theory, not checked:* unpaced Cubic sends in
bursts that the client reads many to a read and ACKs once a read; BBR paces. The server's test of the flag therefore names
`bbr`. Nothing here is measured off loopback or on a phone.

## 6 · Verdict, with its scope

By §4's rule, system by system:

* **Windows: none.** Chrome's ceiling is 168 × 10⁶ B/s, above 1 Gbit/s. The quinn arm's 234 is server-bound (0.95 of a
  core), so it is a lower bound. Not rerun: its rows are at `--peer-ack-every 10`, Chrome's included; the default would
  load the server more, and no move of Chrome's under 26 % would bring it under the bar (Linux's largest was 17 %).
* **macOS: the rule's first row holds (rerun, §5.4).** Chrome's ceiling is 99 × 10⁶ B/s (0.79 Gbit/s), under 125. The
  quinn arm at its best, `quinn-apple`, is at 152 (1.54×) and `quinn` at 143 (1.44×). Both are server-bound (1.05–1.06 of
  a core), so these are lower bounds on the client, and the lower bounds clear the bar. Paired by round, Chrome is the
  slower in 7 of 7 against `quinn-apple` and 6 of 7 against `quinn`; no fill stalled. This reads §4's "not server-bound
  below it" as §4's own else-clause has it (a bound ceiling is a lower bound on the client); read strictly as "not
  server-bound", the cell could not be read at all and would want a server that is not the bottleneck.
* *Superseded 2026-12-26 by the bullet above: the 12-25 macOS reading, its quinn arms at one ACK in 10.* **The rule's
  first row holds, weakly.** Chrome is at 106, under 125 × 10⁶ B/s. The quinn arm is at 124 (1.17×)
  and `quinn-apple` at 120 (1.13×). The server is at 0.78 and 0.84 of a core, under 0.9. By the pre-registered rule that
  is a computer case on macOS, sized next by the app's link. **But the cell is noisy.** Paired by round, quinn beat
  Chrome in 4 of 7 (median ratio 1.01) and `quinn-apple` in 4 of 7 (1.14). The quinn arm stalled in 2 of 7 fills (5 and
  27 × 10⁶ B/s, neither side busy, nothing lost; cause not found). A rerun, or the owner's Mac, would settle it.
* **Linux (control):** Chrome at 162 (189 in the rerun) clears a gigabit. The quinn arm at its best, one ACK in 2, is
  2.3–2.7× faster; the server is not bound.
* **Loss:** the receivers' ACK rate decides N1's 5–9 %. A native client gains it only at a high ACK rate, which costs
  ACKs on Wi-Fi's shared air (`native-quic-on-wifi.md` §3.2 b): the server should not ask a quinn client for one in 10.

**Scope.** Loopback on three cloud runners, one job each. The numbers are the runners' cores, not a laptop's, and no
time is compared across runners. Random series of 800 × 250 KB and 800 × 32 KB. The release's server with its ranked
streams, `bbr` on loopback and `cubic-restart` under loss. Chrome as installed, headed, with no flag but a fresh
profile; the product's `session.js` in a worker, without the viewer's decode or paint. A browser's real load (decode and
paint on the same machine) would lower its ceiling further (*theory*). The app's own link into the page is not counted:
on the route the owner wants, that hop takes back part of any gain (`native-quic-on-wifi.md` §3.2 f). Nothing here is
Wi-Fi, a real link above 50 Mbit/s, or a phone. On macOS the native side is server-bound on the runner, so its
margin over Chrome is a floor; that macOS case is about one gigabit of loopback on a 3-core cloud runner, not a Mac on a
real network.

**Actions (a problem found gets its action the same day).** (1) The server's 2.0× sends to Chrome on a fast Linux
receiver: the bytes the network pays for. A fix row and its review are appended to the queue to measure whether
`bbr-bound` (BBRv3's loss bound, already in the server) holds it to ~1.0× at the same fill. (2) Asking a quinn client for
one ACK in 10 costs 9 % under loss: nothing in the product sends ACK_FREQUENCY (`--peer-ack-every` is a `lab-levers`
flag), so nothing is to be done.

## 7 · For the owner, in plain words

We measured how fast Chrome can take in our series on a computer, against a small native program of ours, on Linux,
Mac and Windows machines in the cloud. On Windows and Linux, Chrome already takes in more than a gigabit a second, so a
native part buys a computer nothing there. On the Mac, Chrome topped out a little below a gigabit and our program a
little above. That passes the bar we set in advance, but only just, and the Mac machine was erratic. Before building
anything for Macs, run it again or on a real Mac. *Rerun 2026-12-26:* the erratic Mac numbers came from a test
setting, the server asking our program to acknowledge less often. With it off, our program took in about one and a half
times what Chrome did on the Mac, in every round but one, with no stall, and our own server, not the program, was what
held it back. So on a Mac, Chrome tops out just under a gigabit a second on a cloud machine, and a native part would take
in more. Whether that matters depends on the link: on a link below a gigabit, Chrome is not the limit. Two side findings. First, the earlier "Chrome is 5–9 % slower under
loss" came from how often each side sends acknowledgements, not from Chrome itself. Second, when Chrome on Linux could
not keep up, our server sent every byte twice; a follow-up row checks the fix we already have.
