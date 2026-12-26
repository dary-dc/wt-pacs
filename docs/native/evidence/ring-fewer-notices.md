# With a wake only for a reader asleep, does Android's shared memory cost no more than the local socket?

Pre-registered 2026-12-25 by the session that built the journal, before any counted run; the commit that pushed this
section is cited in §Results. Fixtures and limits: §Limits. The ring and its link as they stood before this page:
[`shared-memory-one-copy.md`](shared-memory-one-copy.md) §The link; the cost harness:
[`../../app/evidence/link-total-cost.md`](../../app/evidence/link-total-cost.md).

## The decision

On one emulator, the shared memory read in place cost 1.43 times the page's own WebTransport in processor time a GiB,
though it copies least, and put 2.4–2.9 s a GiB on the app's UI thread; moving the posts off the UI thread left
1.7–2.4 s there and 1.30 times the processor (*measured*, `link-total-cost.md` §Results). Every write posted a text
notice: an envelope's head, every 64 KiB, and its end. *Theory:* the price is in those hand-overs, each a message
through Chromium's UI thread (`link-total-cost.md` §Posting from the relay's thread), not in the copies.

| outcome | leads to |
| --- | --- |
| the shared memory with a wake only for a reader asleep (`journal`) is within 10 % of the local socket (`ws`) or under it, in processor time a GiB with decode off and on, and its asked frame comes no later | the shared memory leads on Android, and the phone's kit carries it |
| it is not | the local socket or the port leads there, and the ring is kept only if a phone says otherwise |

"No later" (fixed here): the median over rounds of the visit's median wait of one asked frame is at most the local
socket's × 1.10, or + 1 ms where that is more.

## What can wake the page's reader (*source*, read 2026-12-25)

V8 keeps the waiters of `Atomics.wait` and `Atomics.waitAsync` in its own process: "This library emulates them on all
platforms using mutexes and condition variables for consistency" (`src/execution/futex-emulation.h`, v8 `main` at
`f9ea745002cc`), and a waiter is woken only by `FutexEmulation::Wake`, called by `Atomics.notify` or Wasm's
`atomic.notify` in that process ("Wake |num_waiters_to_wake| threads that are waiting on the given |addr|", the same
file). The app's native part writes from another process and calls neither, so a page waiting on the memory wakes only
at its own timeout: a poll, one timer per wake. A message is the only prompt waker; the question is how few.

## The journal (this branch's)

A second shared memory beside the ring, 64 KiB, posted to the window after it (`MainActivity.kt` `givePort`,
`link=journal`). Words of 32 bits: `written`, `read`, `asleep`, one unused, then 4095 records of four
(`dial`, `at`, `n`, unused). A record means what the `at` notice meant: the envelope placed at `at` has its first `n`
bytes written. The page names each dial (`{"link":"dial",…,"dial":k}`), and the records carry it, so a record an ended
session left is given back if whole rather than read by the next (`app-session.ts` `journalOf`).

| side | does |
| --- | --- |
| the app (`carrier` `Journal::try_tell`) | under one lock: waits while `written − read` is the journal's size, writes the record, stores `written`, then swaps `asleep` to 0; posts `{"link":"wake"}` only if it was 1 |
| the page (`app-session.ts` `Journal.wake`) | on a wake and at each dial's `open` and `close`, before acting on them: reads every record to `written`, storing `read` after each; stores `asleep` = 1; reads `written` once more; if it moved, stores `asleep` = 0 and reads again |

*Why no wake is lost (derived):* every access is sequentially consistent. The page stores `asleep` then loads
`written`; the app stores `written` then swaps `asleep`. In any single order of the four, either the page's load comes
after the app's store, and it reads the record, or the app's swap comes after the page's store, and it posts a wake.
*Corrected 2026-12-26* (a review found it; the probe is a carrier test now): that argument covers memory order, not a
reader stopped between its swap and its post. A session's end stops its readers (`readers.shutdown()`), so a reader
waiting to post its wake on a full port can be stopped with `asleep` already 0: the page was then never woken again,
and every later session of the page hung. The wake also rides the writing dial's port, so with two dials alive a dial's
`close` could be read before its records, its wake queued on the other port. Order is kept per dial, and a lost wake
recovered, by the page reading the journal at each dial's `open` and `close` before acting on them: the app posts a
dial's `close` only after every one of its readers has stopped, on every end (*derived*). By that argument the read at
`close` alone suffices; the read at `open` only reads sooner, and no mutant needs it (`close` alone passes 76 of 76). No wake
is lost mid-session: only `readers.shutdown()`, at a session's end, stops a reader inside its send (corrected 2026-12-26:
it read "a wake lost mid-session is recovered at the next dial's edge"). The text notices, the port's bytes and the places are
unchanged.

*Tested:* the contract runs every clause over the journal (`transport-app-journal`), and two of its own: a record
written while the reader reads the one before is read before it sleeps, and five records to a sleeping reader bring
one wake. The first fails, by name ("hung"), with the second look removed. A wake lost as a session ends (the record
written, the wake never posted, the dial's `close`): the next dial's frame arrives, and a session alive beside it gets
its frame, the page having closed the first; both hung before the edge reads, the second with the read at `open` only
or after the ended dial's check. Rust: a wake only for a reader asleep and once; a full journal waits for the reader;
an envelope's notices as records and one wake; a reader stopped before its wake leaves its record written and the
page taken as woken; a control-stream write the server refuses (`STOP_SENDING`) ends the session with every reader
stopped and the server closed with "done". Mutants caught: §Results; the last test fails with the break put back as `?`
or `readers.shutdown()` dropped (added 2026-12-26; it read "Not tested ... Owed.", the carrier passing 17 of 17 with
the `?`).

## The arms (interleaved, `link-total-cost.yml`'s form)

Five, each visit in a seeded order per round (seed 20261225), decode off then on, five rounds, 1 GiB a visit:
`wt` (the page's own WebTransport), `ws` (the local socket: the page's WebSocket to the loopback relay), `port` (the
shell's Rust QUIC client, every envelope a message, posted from its own thread), `shared` (the shared memory, a text
notice a write, as `shared-memory-one-copy.md` left it after its review's fixes), `journal` (the same memory, a wake
only for a reader asleep). The `port`, `shared` and `journal` arms run the same Rust client, in the app's process; the
relay serves `ws` alone. The series' server runs on the emulator for every arm and is not counted.

## What is read

Per visit, over the fills' window (`read.py`, `wakes.py`): processor time a GiB of every process but the server; the
app's UI thread (its tid is its pid) and the renderers' `CrRendererMain`, each apart; the texts the shell posted to the
page a GiB (`Carrier.texts`); the peak memory (PSS); after the fills, 20 frames asked one at a time, each after a
300 ms pause, and the median of their waits. A visit with a failure, a short fill, an inexact frame, fewer than 20
asks or no window is a miss, named and not counted.

## Predictions (*theory*, before the runs)

* P1: `journal` posts under a tenth of `shared`'s texts a GiB. *Refuted* if over a tenth.
* P2: `journal`'s UI thread a GiB is under half of `shared`'s. *Refuted* if over half.
* P3: `journal`'s processor time a GiB is within 1.10 of `ws`, decode off and on. *Refuted* if over.
* P4: `journal`'s asked frame comes no later than `ws`'s (the rule above): one wake per ask, as one notice was.
  *Refuted* if later.
* P5: every `journal` visit exact, no miss.

## Limits, stated before the runs

One GitHub ubuntu-24.04 runner, its android-36 x86_64 emulator (swiftshader, 4 GiB), the Chromium snapshot's WebView
`link-total-cost.yml` names (162), the demo's first set `dbts_a1` (HTJ2K), server and relay on the emulator. Ratios
between arms interleaved on that one runner only: no time here is a phone's. Where the runner's processor saturates is
read from `runner.txt` and the samples; nothing is claimed past it. The phone's kit is built by the same job and not
run here.

## Setup run (before the counted run; behaviour only)

Run 51855478130 at `9d20306ad`: one round of 256 MiB a visit, every arm, no miss, every frame exact; the Kotlin and
the native part built for both ABIs. Rows: [`run-51855478130-9d20306ad/`](ring-fewer-notices/run-51855478130-9d20306ad/).
Not counted.

## Results, 2026-12-25 (*measured*: ratios between arms interleaved on one runner)

Run 51858124745 at `93d36e816`, this page pushed at `f3acf9fd5` before it. Fixtures as §Limits: one ubuntu-24.04
runner (4 processors), android-36 x86_64 emulator, WebView 162.0.8232.0, `dbts_a1` (56 frames, 67.8 MB a fill), 1 GiB
a visit, 5 rounds, 50 visits, **no miss**, every decode-on frame exact. Rows, verdicts and every visit's samples:
[`run-51858124745-93d36e816/`](ring-fewer-notices/run-51858124745-93d36e816/) (`wakes.py` reads them). Medians over the
rounds; ratios round by round, their range in brackets.

| arm, decode off | s a GiB (× `ws`) | UI thread s a GiB | renderer main s a GiB | texts posted a GiB | asked frame, ms | peak MiB |
| --- | --- | --- | --- | --- | --- | --- |
| `wt` | 12.80 (1.05 [1.00–1.08]) | 0.06 | 0.44 | 0 | 19.9 | 234 |
| `ws` | 12.05 (1) | 0.06 | 0.39 | 0 | 23.6 | 286 |
| `port` | 7.27 (0.60 [0.60–0.91]) | 0.95 | 0.37 | 2 | 55.1 | 306 |
| `shared` | 5.75 (0.47 [0.46–0.76]) | 0.66 | 0.37 | 7 747 | 71.2 | 260 |
| `journal` | 5.11 (0.42 [0.42–0.43]) | 0.45 | 0.37 | 1 416 | 66.6 | 255 |

| arm, decode on | s a GiB (× `ws`) | UI thread | renderer main | texts a GiB | asked frame, ms | peak MiB |
| --- | --- | --- | --- | --- | --- | --- |
| `wt` | 28.73 (1.05 [1.01–1.08]) | 0.07 | 0.74 | 0 | 38.7 | 306 |
| `ws` | 27.98 (1) | 0.08 | 0.70 | 0 | 62.1 | 358 |
| `port` | 24.35 (0.87 [0.85–0.90]) | 0.97 | 0.71 | 2 | 64.9 | 425 |
| `shared` | 21.66 (0.78 [0.77–0.79]) | 0.57 | 0.72 | 3 518 | 57.6 | 320 |
| `journal` | 21.46 (0.78 [0.76–0.79]) | 0.505 | 0.71 | 864 | 57.7 | 318 |

`journal` against `shared`, round by round: processor 0.57–0.93 (decode off), 0.98–1.00 (on); texts 0.16–0.25 and
0.23–0.31; the UI thread 0.41–0.73 and 0.86–1.00. The asked frames' waits are wide in every arm (decode off, p10–p90:
`ws` 14.6–71.6 ms, `journal` 34.4–121.2, `port` 12.6–99.5, `wt` 15.3–31.2).

*Where the host saturates:* the counted processes used 0.47–1.04 of the emulator's four processors during the fills,
in every arm, the series server not counted though it shares the emulator (6.3 s beside the counted 8.4 s in round 1's
`journal` visit, decode off); neither the emulator's total nor its own load on the runner was sampled, so neither's
saturation is known and no ratio is claimed beyond this runner.

Mutants (this branch): the page's reader without its second look (the clause fails as "hung"), the ended dial's whole
envelope not given back, the wake ignored: caught; the dial left in the reader's table after its end: survives, as
equivalent (the ended session's own reader gives the same envelope back). Rust: the asleep word read and not swapped,
a wake always, a full journal off by one, a wake posted for every record: caught. `wakes.py`: the UI thread not told
apart, the ratio not round by round, a short ask count not a miss: caught.

Predictions: **P1 refuted** (`journal` posts 0.16–0.31 of `shared`'s texts, not under a tenth: the page's reader keeps
up with the network, so most records find it asleep: *theory*, not measured). **P2 refuted** (the UI thread 0.41–1.00 of `shared`'s, not under
half). **P3 held** (0.42 and 0.78 × `ws`). **P4 refuted with decode off** (66.6 ms against the bound 25.9), held with it
on (57.7 against 68.3); `port` (55.1 ms) and `shared` (71.2) are also later than the socket, so the wait is the app's
carrier's, not the notices'. **P5
held.**

## Rerun, 2026-12-26 (*measured*: ratios between arms interleaved on one runner)

Run 51869147039 at `5f37b515c`, the protocol as written, with each ask's hops stamped and the Rust client's socket
given Chromium's receive buffer (capped at 256 KiB on this emulator: `carrier-ask-wait.md` §The change). Fixtures as
§Limits, another runner of the same kind, about twice as fast (`ws` 6.3 s a GiB against 12.1); 50 visits, **no miss**,
every decode-on frame exact. Rows: [`run-51869147039-5f37b515c/`](ring-fewer-notices/run-51869147039-5f37b515c/).

| arm | s a GiB, off (× `ws`) | on (× `ws`) | UI thread s a GiB, off | texts a GiB, off | asked frame ms, off | on | peak MiB, off |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `wt` | 6.58 (1.05 [0.99–1.10]) | 16.32 (1.02 [0.95–1.04]) | 0.05 | 0 | 9.3 | 21.5 | 223 |
| `ws` | 6.28 (1) | 16.00 (1) | 0.05 | 0 | 10.8 | 21.5 | 282 |
| `port` | 4.86 (0.76 [0.74–0.80]) | 14.86 (0.93 [0.92–0.98]) | 0.62 | 2 | 21.3 | 23.1 | 329 |
| `shared` | 3.41 (0.54 [0.52–0.60]) | 13.54 (0.85 [0.81–0.89]) | 0.30 | 6 807 | 31.7 | 21.7 | 257 |
| `journal` | 3.24 (0.51 [0.50–0.53]) | 13.22 (0.83 [0.80–0.84]) | 0.23 | 930 | 24.2 | 32.3 | 257 |

The processor half of the rule holds again (`journal` 0.51 and 0.83 × `ws`); the asked frame's does not (24.2 ms
against the bound 11.8 decode off, 32.3 against 23.7 on). Where the wait goes: `carrier-ask-wait.md` §Results.

## Rerun 2, 2026-12-26 (*measured*: ratios between arms interleaved on one runner)

Run 51887324138 at `e64877a19`, the protocol as written, the server on its default `bbr` as before, with each ask's
losses counted at both ends ([`asked-frame-steps.md`](asked-frame-steps.md) §What is read) and the server's A/B after
it. Fixtures as §Limits, a slower runner of the kind (`ws` 12.3 s a GiB); 50 visits, **no miss**. Rows:
[`run-51887324138-e64877a19/`](ring-fewer-notices/run-51887324138-e64877a19/).

| arm | s a GiB, off (× `ws`) | on (× `ws`) | UI thread s a GiB, off | texts a GiB, off | asked frame ms, off | on | peak MiB, off |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `wt` | 12.91 (1.05 [1.02–1.05]) | 29.41 (1.04 [1.03–1.05]) | 0.07 | 0 | 21.8 | 44.1 | 232 |
| `ws` | 12.30 (1) | 28.26 (1) | 0.06 | 0 | 24.2 | 46.4 | 283 |
| `port` | 6.97 (0.57 [0.56–0.85]) | 24.25 (0.85 [0.85–0.88]) | 0.96 | 2 | 42.1 | 62.0 | 344 |
| `shared` | 5.19 (0.42 [0.41–0.67]) | 22.11 (0.78 [0.77–0.79]) | 0.53 | 4 836 | 39.7 | 39.0 | 262 |
| `journal` | 4.77 (0.39 [0.38–0.40]) | 21.86 (0.77 [0.77–0.78]) | 0.41 | 444 | 35.7 | 44.6 | 264 |

The processor half of the rule holds a third time (`journal` 0.39 and 0.77 × `ws`); the asked frame's holds decode on
(44.6 against the bound 51.0) and not off (35.7 against 26.6). Under the same server the Rust clients' asks lose
28–37 thousand packets in 100 asks against Chromium's 2–3 thousand, and send 1.35–1.46× for each byte needed against
1.04–1.05, the asks' sums (`asked-frame-steps.md` §Results; *corrected 2026-12-26*: this said 1.33–1.52 against
1.03–1.05, medians).

## Rerun 3, 2026-12-26: the server on its loss bound (*measured*: ratios between arms interleaved on one runner)

Run 51896160970 at `65d4c3f40`, the protocol as written but for the server's controller, `bbr-bound` for every arm
([`asked-frame-steps.md`](asked-frame-steps.md) §Protocol under the bound, its predictions pushed with it). Fixtures as
§Limits; 50 visits, **no miss**. Rows: [`run-51896160970-65d4c3f40/`](ring-fewer-notices/run-51896160970-65d4c3f40/).

| arm | s a GiB, off (× `ws`) | on (× `ws`) | UI thread s a GiB, off | texts a GiB, off | asked frame ms, off | on | peak MiB, off |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `wt` | 9.86 (1.10 [1.08–1.11]) | 23.66 (1.03 [1.01–1.05]) | 0.05 | 0 | 14.4 | 37.0 | 257 |
| `ws` | 8.96 (1) | 22.86 (1) | 0.06 | 0 | 14.2 | 37.3 | 272 |
| `port` | 5.96 (0.66 [0.66–0.67]) | 20.43 (0.89 [0.88–0.90]) | 0.84 | 2 | 13.3 | 32.4 | 313 |
| `shared` | 4.40 (0.48 [0.48–0.79]) | 18.36 (0.81 [0.78–0.83]) | 0.43 | 6 193 | 9.1 | 29.3 | 256 |
| `journal` | 4.09 (0.45 [0.44–0.46]) | 17.97 (0.79 [0.77–0.80]) | 0.34 | 743 | 10.2 | 28.1 | 242 |

Both halves of the rule hold: `journal` 0.45 and 0.79 × `ws`'s processor time, and its asked frame 10.2 ms against the
bound 15.6 decode off, 28.1 against 41.0 on.

## Verdict (one emulator, WebView 162; ratios on one runner, not a phone's)

By the rule fixed above the outcome is the second: the journal costs far less than the local socket a GiB (0.42 and
0.78 of it) but its asked frame comes later with decode off (67 ms against 24), so it does not lead yet. The lateness is
shared by every arm through the app's Rust carrier (`port` 55 ms, `shared` 71 ms), and is not the ring's. *Corrected
2026-12-26:* this said the lateness was the carrier's to remove. It is not its hand-overs, each under 1 ms: it is the
frame's bytes arriving at the Rust QUIC client in steps of about 30 ms, the relay behind `ws` included, Chromium's
client far less (`carrier-ask-wait.md` §Verdict). The rerun (§Rerun) gives the same outcome on a faster runner. Against the ring notice by notice, the journal posts a fifth of the texts, takes a
third less of the UI thread with decode off, and costs the same or less, with no frame later: it replaces it (a
choice outside the pre-registered rule, which compares with `ws` only).
*Corrected 2026-12-26:* this was provisional until the asked frame through the Rust client was no later than the
socket's. That lateness is the server's sends under `bbr` to a Rust client behind on the loopback
(`asked-frame-steps.md` §Verdict); with the server's loss bound the journal meets both halves of the rule (§Rerun 3):
**the first outcome, where the server bounds its sends**. On the server's default `bbr` it stays the second decode off,
until the default for a receiver behind is decided (`asked-frame-steps.md` §Verdict, its last sentences).

## In plain words, for the owner

On Android the app used to send the page a short message every time a piece of a frame landed in the memory both
share. Now the app writes those notes into a second shared memory and sends a single "wake up" only when the page has
said it is asleep. That cut the messages to about a fifth and lightened the app's main thread, and the shared memory
now uses well under the local socket's processor time for the same gigabyte. One thing still fails our bar: a single
frame asked on its own takes about three times as long through the app's native part as through the local socket,
whichever of the app's links carries it. That is a delay in the network code receiving the frame (the same code sits
behind the local socket), not in this change nor in the app's hand-overs, and the next row looks for it. Until it is fixed the recommendation stays provisional.
*Corrected 2026-12-26:* the next row found it: the server sent the frame faster than the network code could take it in,
and the server's existing mode that slows down on loss fixes it here, after which the journal wins on both counts.
Whether that mode becomes the server's default is decided elsewhere.
*Corrected 2026-12-26:* a review found a narrow moment, as a connection closes, where the app could mark the page as
woken and be stopped before the wake left; the page then slept for good and every later connection stalled. The page
now also reads the shared notes whenever a connection opens or closes, so a lost wake is picked up at the next one.
