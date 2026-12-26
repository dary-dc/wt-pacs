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

## 6 · Verdict, with its scope

By §4's rule, system by system:

* **Windows: none.** Chrome's ceiling is 168 × 10⁶ B/s, above 1 Gbit/s. The quinn arm's 234 is server-bound (0.95 of a
  core), so it is a lower bound.
* **macOS: the rule's first row holds, weakly.** Chrome is at 106, under 125 × 10⁶ B/s. The quinn arm is at 124 (1.17×)
  and `quinn-apple` at 120 (1.13×). The server is at 0.78 and 0.84 of a core, under 0.9. By the pre-registered rule that
  is a computer case on macOS, sized next by the app's link. **But the cell is noisy.** Paired by round, quinn beat
  Chrome in 4 of 7 (median ratio 1.01) and `quinn-apple` in 4 of 7 (1.14). The quinn arm stalled in 2 of 7 fills (5 and
  27 × 10⁶ B/s, neither side busy, nothing lost; cause not found). A rerun, or the owner's Mac, would settle it.
* **Linux (control):** Chrome at 162 clears a gigabit. The quinn arms are 2.4–2.7× faster; the server is not bound.
* **Loss:** the receivers' ACK rate decides N1's 5–9 %. A native client gains it only at a high ACK rate, which costs
  ACKs on Wi-Fi's shared air (`native-quic-on-wifi.md` §3.2 b): the server should not ask a quinn client for one in 10.

**Scope.** Loopback on three cloud runners, one job each. The numbers are the runners' cores, not a laptop's, and no
time is compared across runners. Random series of 800 × 250 KB and 800 × 32 KB. The release's server with its ranked
streams, `bbr` on loopback and `cubic-restart` under loss. Chrome as installed, headed, with no flag but a fresh
profile; the product's `session.js` in a worker, without the viewer's decode or paint. A browser's real load (decode and
paint on the same machine) would lower its ceiling further (*theory*). The app's own link into the page is not counted:
on the route the owner wants, that hop takes back part of any gain (`native-quic-on-wifi.md` §3.2 f). Nothing here is
Wi-Fi, a real link above 50 Mbit/s, or a phone.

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
anything for Macs, run it again or on a real Mac. Two side findings. First, the earlier "Chrome is 5–9 % slower under
loss" came from how often each side sends acknowledgements, not from Chrome itself. Second, when Chrome on Linux could
not keep up, our server sent every byte twice; a follow-up row checks the fix we already have.
