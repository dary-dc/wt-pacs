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

## 4 · Metrics and rule

* **CPU per 10⁶ B** = client CPU ms ÷ (frames × frame size ÷ 10⁶), median and range of 7.
* **Ceiling** = frames × frame size ÷ fill time, 10⁶ B/s, median of 7, on `loop-250k`. A ceiling is the client's only
  where the server is under 0.9 of a core over the fill and the client's tree is not at the runner's core count; else
  the cell says "the server binds" and claims a lower bound on the client.
* **Rule:** §1's first row on a system where the quinn arm's (or `quinn-apple`'s) median ceiling > 1.05 × Chrome's, the
  quinn arm's ceiling is not server-bound below it, and Chrome's < 125 × 10⁶ B/s. Loss cell: P4 read on the median ratio
  of each round's Chrome fill time to the arm's.
* Misses are reported (a fill that times out or is not exact is a row with its error, never dropped).

## 5 · Results

Not run yet.
