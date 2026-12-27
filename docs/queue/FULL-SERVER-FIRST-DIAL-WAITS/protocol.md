# FULL-SERVER-FIRST-DIAL-WAITS: the refused cell, parent against the fix (pre-registered 2026-12-27 02:50 UTC, before the first counted run)

**Decision.** Whether a reader turned away by a full server gets the picture once a seat frees, without reloading, under
the fix on `claude/full-server-first-dial-waits` (`7b03813c93`), against its parent `claude/release-next` (`edf816bd5d`).

**Outcomes.** (a) The fix shows frame 1 after the first tab closes in every counted visit and raises no page error,
the parent as measured by RELEASE-NEXT-WHOLE-REVIEW (A1, never): the fix stands. (b) The fix shows frame 1 in some
visits only, or raises a page error: the row looks for the cause before ending (a browser holding dials back, the seat
given back late). (c) The parent shows frame 1: A1 did not reproduce here; the row says so and the verdict is the unit
test's only.

**Predictions** (*derived* from the code): parent, 7 dials by the second tab, `afterCloseMs` null, one page error
"the downloader failed to start: Opening handshake failed."; fix, a dial about every `redialMs` (1 s) while the seat is
held, so about 10 refused dials in the 10 s before the close (about 60 a minute from one waiting reader), `afterCloseMs`
under 3 s (one `redialMs` plus a dial and the opening run's first frame on the cellular link), no page error, the status
line naming the wait. Refuted by: any fix visit with `afterCloseMs` null or a page error; refusals a minute above 120.

**Protocol.** `lab/release-whole/run.mjs` from `claude/release-next-whole` `e64156c69` run as written, `--cells refused
--link cellular --rounds 5 --seed full-server-first-dial-waits-2026-12-27`, arms `parent` and `fix` interleaved in the
script's seeded order, both on one `series-server` build (the change is client-only). Fixture: `fixture.py`'s 64 frames
of 1024×1024 at 12 bits, lossless HTJ2K. Read: `afterCloseMs`, `pageErrors`, `dials` (the relay's flows to the client,
one a dial), `refusedStatus`. Refusals a minute: (dials − 2) over the second tab's wait (10 s, plus the close and
`afterCloseMs`), *derived*. Misses reported, none dropped. Limits: one cloud container, headless Chromium, the
userspace relay, loopback; behaviour only, no time quoted as a phone's.
