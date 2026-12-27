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

## Fixtures and limits

Simulators on shared runners: behaviour, and ratios between arms of one job. The carrier is Swift, not our Rust; its
copy into the ring is the same one our Rust would make. The meter counts every task on the main thread, so it reads the
link's cost only as a difference between arms. No iPhone was used.
