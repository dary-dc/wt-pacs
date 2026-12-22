# WEBSOCKET-FALLBACK-DESIGN-REVIEW: findings on PR 622 (`claude/websocket-fallback` 79b19c1a4)

Blind review, 2026-12-22. Read against `claude/release-v0` aa8e4958e and `origin/claude/safari-session`'s rows. An advocate for
each option (A, B, C, D) argued its best-effort shape. All four advocacies ran in one read-only subagent of this session, which wrote none of the work.
Nothing was run. Fixtures are the page's own: reading of the code plus quoted measurements. No phone, no real network.

## Checked true (derived from code unless labelled)

* The client is chosen once at load: `client/viewer/head.js:39` (`q.get("client") ?? t.client ?? "ts"`), imported once (`downloader.js:814`).
* UDP swallowed: `settleWithin` (`frame-session.ts:41-49`) names a `DialTimeoutError` only at the 5 s `dialMs`. A `ready` rejected at 4 s is
  some other error, so `firstDial` throws at once (`downloader.js:868`) and the start posts `failed` (`:935`). The 4 004 ms is measured
  (ARCHITECTURE §The TCP fallback, headless Chromium). Firefox's timeout is not measured; the row is scoped to Chromium.
* No WebTransport: `new WebTransport` (`session.ts:37`) throws a ReferenceError, not a deadline, so there is no retry.
* The stall watch: `quietMs` starts at `stallMs` 3 s (`:786`), doubles at each firing (`:601`) and is reset only in `start()`.
  Recomputed: stalls after frames 7, 14, …, 49 give 3+6+12+24+48+96+192 = **381 s** for 50 frames. The 15 s ask timeout
  (`frame-session.ts:9`, then `lost(true)` at `downloader.js:506`) bounds asks only.
* The race: `race-session.ts` is 40 lines. Outside docs it is referenced only by `contract/adapters.ts:46`, `build.sh` and the absence
  checks. No page reaches it. It dials both (`:20-23`) and closes the loser (`:35`).
* The user agent (measured): all 24 rows on `claude/safari-session:lab/safari-session/rows/` carry one string, `… Version/27.2
  Safari/605.1.15`, on macos-15 and macos-26 (rechecked here with `git grep`). The rows also read `webTransport: "function"` on both,
  so feature detection cannot separate them either. This strengthens the page's case against A.
* RFC 8305 §5's quote matches the RFC's text. D = 1 s missed above ~475 ms round trip: 1000 / 2.1 ≈ 476 (theory, as labelled).

## Blockers

None. Every fact the recommendation rests on holds.

## Minor (the page's author may fix them; none changes the choice)

* **m1 — B's memory cannot live in `localStorage` in `downloader.js`.** The downloader is a dedicated worker (top-level `onmessage`,
  `downloader.js:896`), and workers have no `localStorage`. Two fixes:
  * IndexedDB in the worker;
  * the page reads the key and passes it in the start config, and the worker posts back "remember" (as `telemetry.js` and `list.js`
    already use `localStorage` on the page side).

  Either fix touches `head.js` or `viewer.js` and adds lines past "+20 in `downloader.js`".
* **m2 — macOS 26's rate.** "One session in three stopped" and A's "2 of 3 rounds whole" hold for the 1 MiB rows only. Across the
  intro's "3 + 3 rounds a frame size" it is 1 WebTransport session stalled in 6 (measured, PR 607's rows).
* **m3 — internal inconsistency.** The page removes `race-session.ts` yet says B's head-start variant "would reuse `race-session.ts`
  with a delay". It should say the variant would rebuild it, from history.
* **m4 — a label stretched.** The Recommendation's "gives away QUIC for nothing (measured on loopback)" applies a loopback result to
  short links, which were not measured; §D labels the same claim theory. The page's own 90 Mbit/s, 2 ms tie also says losing QUIC
  cost little there. D's sound costs are a second handshake on every dial and an outcome that cannot be predicted. Those still rank it
  below B + C.
* **m5 — omission.** "What the WebSocket costs a reader" leaves out the sourced "up to 45.2 % slower at 1 Gbit/s on desktops"
  (`docs/design/wire.md:46`).

## The advocates, in one line each

* **A**, at its best: `typeof WebTransport` plus a Safari switch after a stall. It still fails the UDP-blocked network, so it needs B anyway.
* **B**, at its best: as written, with the memory moved to IndexedDB or the page (m1).
* **C**, at its best: as written, with the flag set by both `lost(true)` callers (the stall and the ask timeout).
* **D**, at its best: race the first dial only, or give QUIC a head start, and remember the winner. That is B's variant. The naive race
  stays below B + C on the second handshake per dial (m4).

ready to merge: claude/websocket-fallback, 79b19c1a4
