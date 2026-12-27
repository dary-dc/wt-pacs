# Is iOS 27's named buffer the iPhone's link in route A?

*Written 2026-12-27 by one session. Labels: **source**, **derived**, **theory**, **measured** (the iOS simulators on
GitHub's runners: behaviour, and times only as ratios between arms interleaved in one job, never a phone's).* It follows
*ND*, `docs/app/evidence/iphone-memory-doors.md` on `claude/iphone-named-buffer-live` at `0b08523fe` (PR 1074): the
named buffer is live on iOS 27.2's simulator, read on the page's main thread only, 1.19 ms a MiB by the plain loop
against the scheme's 3.00 (run 52155015626); its review found that the next train's tag shares only a page-aligned
span, and that the scheme arm built its frame inside the timed loop. This page builds *ND* §The named buffer as a link.

## The decision

| outcome | leads to |
| --- | --- |
| the whole page runs over the buffer, exact, the ring's limit holds, and the page's main thread pays no more than under the scheme | the buffer is the iPhone's link on iOS 27, the scheme where the system has no buffer; `page-kept-whole.md` §1's iPhone line names it |
| it runs exact but the main thread pays more than the scheme | the scheme stays the iPhone's link; the buffer is noted with its price |
| it is not exact, or a full ring writes over what the page has not read | the scheme stays; the failure is named |

## The link (built, `lab/viewer-shell/ios/`)

* **One memory, shared once.** The shell maps one file twice, read-only and writable, a ring of slots of 1 MiB each, and
  adds the read-only view once as the buffer `ring` (`NamedLink.swift`). Each slot starts on a page: at
  `WebKit-7626.1.17.10.8` only a span whose start and end are page-aligned is shared, else it is copied (*ND*'s review).
* **The app's side.** The shell's carrier, standing in for our Rust in the app (it relays the loopback relay's messages,
  as the scheme's carrier does), writes each media message into free slots, a message larger than a slot in several,
  and tells the page by `callAsyncJavaScript`: the dial, the slot and its length, numbers only. Text messages go the same
  way, in order. A slot is free again at the page's answer; with no free slot the carrier waits, and reads nothing more
  from the relay until every part is in the ring.
* **The page's side.** A script the shell injects before the page's own (`named-link.js`) reads the slot's units on the
  main thread into a new `ArrayBuffer` (one pass, the only copy in the page), transfers it to our worker, drops the
  string and answers. To our worker it is the port link of `client/transport/ts/app-session.ts` with no shared memory,
  Android's messages link: **no change to `app-session.ts`**.
* **Picked by what the system offers.** `--link auto` is the buffer when `addBuffer:name:contentWorld:` answers, else
  the scheme (iOS 26).

## Predictions (*theory*, written before the first counted run)

* **Q1.** A whole fill with a scroll across it (the viewer check, the sawtooth trace) is exact by digest on all three
  arms, and the shell's counters show each arm's bytes on its own carrier only.
* **Q2.** The slow page (each notice handled 20 ms late) on a ring of four slots stays exact; the carrier waits for a
  free slot more than once; no slot is written while owed.
* **Q3.** The mutant (a slot free at its notice, not at the answer) under the slow page fails the digest, and the
  carrier counts writes over owed slots. Refuted: exact under the mutant (the test cannot see an overwrite).
* **Q4.** The page's main thread during the fill, by the meter of posted messages: buffer below the scheme, both above
  the loopback WebSocket (whose frames go to the worker without the main thread). Refuted: buffer at or above the scheme.
* **Q5.** A step's paint while the fill crosses (the load visit): no arm's frame gaps worse than the scheme's.
* **Q6.** On iOS 26 `auto` picks the scheme and the check is exact.

## Protocol

* **Fixtures.** The demo's first series `dbts_a1` (`scripts/demo-series.sh`), the product's viewer page, the series server
  under `--raw-quic` and the loopback relay on the runner. iOS 27.2 on GitHub's `xcode-27` runner, an iPhone 16; iOS 26 on
  `macos-26`, one check visit with `--link auto`. Workflow `iphone-named-buffer-link.yml`, script `named-link.sh`.
* **Arms, interleaved.** buffer, scheme, ws; three rounds, each round's order shuffled from seed 20261227 + round; in each
  round one check visit per arm, then one load visit per arm (phases idle, wheel, slider in the seeded order). Each
  visit a fresh launch with a non-persistent website store, so no visit reads an earlier one's cache. Then the slow page
  and its mutant, once each, on the buffer.
* **Read.** Exactness: the check's `received`, `exact`, `inexact` and read-backs (`lab/viewer-shell/verdict.py`'s
  rule). What carried the bytes: the shell's counters (ring bytes, slot writes, full-ring waits, most owed, overwrites;
  scheme bytes). The main thread: the meter's busy time over the visit and the bridge's own pass time, a MiB. Paint:
  the load visit's frame gaps and frames shown by phase.
* **Counted run.** The first run of this workflow at a commit after this page whose visits all answer; earlier runs
  are setup and are listed with what each stopped at. Misses are reported.

### Amendment, 2026-12-27, before the counted run

Two setup runs (rows: [`runs/`](iphone-named-buffer-link/runs/)). **52164673714** at `536f965cd`: the workflow built only
the product's transports, so `app-session.js` was missing and every arm but ws failed at the downloader's import
(ws exact 56 of 56 on iOS 27.2); fixed. **52167115713** at `2c704ca95`, one round: every visit answered. The buffer was
exact 56 of 56, but the bridge's `asUTF16String()` of the whole 8 MiB ring cost 1474 ms over 1069 notices (1.4 ms
each), against 120 ms for the passes themselves; with 4 slots, 0.21 ms each. So the string's cost grows with the
buffer, not the slot (*measured*, one visit each; the cause not read in source). Lest the buffer lose to that form, the
counted run adds the arm **buffer-slots**: the same mapping, each slot also added as its own buffer `ring<k>`, the
page reading only the slot's (still one memory shared once). Arms: buffer, buffer-slots, scheme, ws, interleaved as
above. Q4 is read for both buffer arms.

## Results (*measured*, run 52171714477 at `2e610df49`; behaviour, and ratios between arms of this one job)

iOS 27.2 simulator (WebKit 8625.2.8.10.7) on `xcode-27` (macOS 27.0.1, Xcode 27.3), an iPhone 16; iOS 26.5 (WebKit
8624.2.5.10.4) on `macos-26` (macOS 26.7.3, Xcode 26.6). Every visit answered. Rows and the table
`named_link_table.py` makes from them: [`runs/52171714477-2e610df49-ios27/`](iphone-named-buffer-link/runs/52171714477-2e610df49-ios27/),
[`…-ios26/`](iphone-named-buffer-link/runs/52171714477-2e610df49-ios26/).

**The check (a fill of 56 frames with the sawtooth's steps across it), by round:**

| arm | exact (verdict.py's rule) | bytes on the arm's own carrier | main thread, meter, ms a MiB | the bridge's string and pass, ms a MiB | ring full, waits |
| --- | --- | --- | --- | --- | --- |
| buffer (one buffer for the ring) | 3 of 3 | ring 74.1, 67.8, 79.2 MB; scheme 0 | 54.8, 70.8, 55.0 | 24.0, 24.2, 23.4 | 188, 170, 197 (8 owed at most) |
| buffer-slots (each slot its own) | 3 of 3 | ring 75.4, 77.9, 89.3 MB; scheme 0 | 31.0, 26.3, 25.5 | 3.09, 3.00, 2.49 | 19, 22, 29 (8) |
| scheme | **2 of 3**: round 2 received 28 of 56 in the check's 60 s, none inexact | scheme 67.8, 45.0, 83.0 MB; ring 0 | 33.7, (103.3, the stalled visit), 28.6 | — | — |
| ws | 3 of 3 | none through the app (the page's socket to the relay) | 22.8, 19.5, 24.7 (*derived*: by the median bytes of the other arms) | — | — |

By round, where both were exact: buffer-slots ÷ scheme 0.92 and 0.89; buffer ÷ scheme 1.63 and 1.92; ws ÷ scheme 0.68
and 0.86. The bytes differ between visits of one arm (67.8 to 89.3 MB) by the frames the trace's steps ask again; each
arm's figure is divided by its own.

* **Q1 holds** but for the scheme's round 2, a fill that stopped short, not a wrong frame (a miss, reported; its cause
  not read). Each arm's bytes are on its own carrier only.
* **Q2 holds.** The slow page on 4 slots: exact, 1093 waits for a free slot, at most 4 owed, 0 writes over an owed slot.
* **Q3 holds, in another form than predicted.** The mutant wrote over an owed slot 18 times in its first 26 writes; the
  page then received no frame at all ("no result in 300 s"): the overwritten bytes broke the stream's framing before
  any frame reached the digest. The test sees an overwrite; it is not exact under the mutant.
* **Q4: holds for buffer-slots, refuted for one buffer.** buffer-slots sits below the scheme in both rounds where both
  were exact, by 8 and 11 %; one buffer for the whole ring costs 1.6 to 1.9 × the scheme, its string alone 1.28 to 1.33 ms a
  notice against 0.06 to 0.10 for a slot's (the bridge's own clock); the pass itself 1.4 to 2.4 ms a MiB in both. ws is the lowest of all, as predicted. The meter's spread
  between rounds of one arm (up to 22 %) is wider than the gap between buffer-slots and the scheme: **about the scheme's,
  not shown lower**.
* **Q5 is not tested.** The load visit waits 4 s before each phase, and by then the fill was over in 34 of the 36
  phases (the status line's count, 56 of 56); only two buffer phases crossed a fill. The frame gaps of steps after the
  fill are in the table file; they do not answer Q5.
* **Q6 holds.** iOS 26.5: no named buffer, `auto` took the scheme, 56 of 56 exact, 77.9 MB on the scheme.

## Verdict (scope: iOS 27.2 and 26.5 simulators, one job each, three rounds; behaviour and ratios, no iPhone's time)

**By the decision's first row, provisionally: the named buffer, each slot its own buffer, is the iPhone's link on iOS 27,
and the scheme where the system has none.** It carried the whole page exact in 6 of 6 visits (both forms), held a full
ring without writing over it, and the mutant was caught; the page's main thread paid about what it pays under the
scheme (0.89 and 0.92 ×, within the rounds' spread), not more. The form matters: the same ring read as one buffer costs
1.6 to 1.9 × the scheme. *Provisional* because Q5 (a step painted while a fill crosses) is not measured, and because the
margin over the scheme is inside the meter's spread. The loopback WebSocket stays the cheapest for the main thread
(0.68 and 0.86 × the scheme), with a socket to reopen at each return (`page-kept-whole.md` §1).

## What it changes

* `page-kept-whole.md` §1's iOS row gains the named buffer as the next link where iOS 27 offers it, this run beside it.
* The figure *ND* gives for the buffer's pass (1.19 ms a MiB, a string of a 1 MiB buffer, no transfer, no meter
  running) is not the link's: here the slot's string and pass with its transfer cost 2.5 to 3.1 ms a MiB, and the
  link's whole main-thread cost is a meter's reading beside the scheme's. *ND*'s pages are on `claude/iphone-named-buffer-live`
  (PR 1074), unmerged: the fix row that carries this figure there is appended to the queue.
* Owed: Q5, a load visit whose phases start at the dial, so the steps cross the fill; the time a write takes to show
  (here only after a reply); an iPhone's times.

## Fixtures and limits

Simulators on shared runners: behaviour, and ratios between arms of one job. The carrier is Swift, not our Rust; its
copy into the ring is the same one our Rust would make. The meter counts every task on the main thread, so it reads the
link's cost only as a difference between arms. No iPhone was used.

## For the owner, in plain words

On iOS 27 the app can hand the page a block of its own memory that the page reads without the system copying it. We
built the page's link on it: the app writes each piece of a picture into one of eight 1 MiB places in that memory, tells
the page which, and the page copies it out and says "done" so the place can be reused. On the iPhone simulator the whole
viewer ran over it with every picture exact, a slow page made the app wait rather than overwrite, and a deliberately
broken app (reusing a place too early) was caught. How the page reads matters: reading each place on its own cost the
page about what the app's own web address costs it today (about 0.9 ×), while reading the whole memory at once cost
almost twice as much. So on iOS 27 this is the link to use where the app does not open a local socket, with the app's
address kept for older iPhones; it is provisional until we measure a scroll during loading and an actual iPhone.
