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
| the page (`app-session.ts` `Journal.wake`) | reads every record to `written`, storing `read` after each; stores `asleep` = 1; reads `written` once more; if it moved, stores `asleep` = 0 and reads again |

*Why no wake is lost (derived):* every access is sequentially consistent. The page stores `asleep` then loads
`written`; the app stores `written` then swaps `asleep`. In any single order of the four, either the page's load comes
after the app's store, and it reads the record, or the app's swap comes after the page's store, and it posts a wake.
Order with the port's other messages is kept: while `asleep` is 0 either a wake is already queued ahead of the app's
next message, or the page is inside `wake`, which does not return while `written` has moved. The text notices, the
port's bytes and the places are unchanged.

*Tested:* the contract runs every clause over the journal (`transport-app-journal`), and two of its own: a record
written while the reader reads the one before is read before it sleeps, and five records to a sleeping reader bring
one wake. The first fails, by name ("hung"), with the second look removed. Rust: a wake only for a reader asleep and
once; a full journal waits for the reader; an envelope's notices as records and one wake. Mutants caught: §Results.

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
