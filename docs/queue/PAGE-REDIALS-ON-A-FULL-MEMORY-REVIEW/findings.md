# PAGE-REDIALS-ON-A-FULL-MEMORY-REVIEW: findings

Reviewed 2026-12-27 by a session that wrote none of the work: PR 1082, `claude/page-redials-on-a-full-memory` at
`36319b366`, against its brief and the queue file's §Reviews. Target `claude/route-a-app-shared-memory` `a11f87362`
is an ancestor (no merge needed to check it).

## What was checked and held

* **Page before the first counted run.** Protocol `bfbe0e705` committed 22:53:06 UTC, its 1 s wording `8a90438fb`
  22:53:14; run 52184243935 created 22:54:23 at `b33013de2` (GitHub's API). The rerun 52186702654 at `045645a28`
  has the fix `7ed62c9a1` and the mutant step `6b92bcaa5` as ancestors.
* **Rows recounted** by a script of this review's own (ClientHellos `wt-pacs/1`, the sum of
  `server_udp_bytes_by_s` over 67 815 143, `ringCounts`, `exact`): every number in both tables and the mutant's
  row matches the page (12, 12 / 2.788, 2.642 before; 2, 1 / 1.243, 1.114 fixed; 13 / 2.784 mutant; fill and 1 s
  arms 1 dial, 1.024–1.029). Claims stay inside the fixture (one emulator, WebView 162, one series, behaviour only).
* **Mutants redone** (local container; the contract run from the committed bundles rebuilt by `build.sh`, the WASM
  prerequisite skipped in a scratch copy of `run.mjs`, as the row did; `dist/session.js` rebuilt byte-identical to
  `manifest.sha256`): carrier `cargo test` 19/19, and with the `FULL` send removed
  `a_reader_waits_for_a_held_place_to_come_back` fails. Contract `transport-app-shared` 74/74, `-journal` 78/78
  (the row's Resume says 76: a count, not a finding). The row's three mutants each fail a clause on both links:
  M1 the page ignoring `full`, M2 `stats` reading `lastByteAt`, M3 `heardAt` always now (two clauses).
* Nothing outside the brief changed; the workflow is push-only to its branch, `contents: read`, actions pinned, no
  secret; comment budget ok; `docs/lines/app.md` 12 278 bytes, under 12 288.

## B1 (blocker, *derived*, not reproduced): a hold the page does not have can blind the stall watch on a dead path

`Ring::take` (`lib.rs`) tells `full` whenever no place is free, but a place is taken whole at the envelope's head,
before its bytes arrive, and the carrier reads every uni stream at once (`readers.spawn` per `accept_uni`). So the
memory can be full of the app's own places still being written, with the page holding nothing. The page then sets
`pageHolds` and counts the session heard until a landing or a give-back. If the path dies right after that `full`
(the last head read before the silence), neither comes: `heardAt()` is `now` for good, the stall watch never fires and
no frame waiter times out (`expire` reads `heardAt()` too). Before the fix the watch re-dialled at 3 s; after it the
page waits until the carrier's QUIC connection idles out (quinn's default idle timeout; *theory*, not read here).
Not covered by any test (a fake app whose memory is full of its own unfinished places, then silent).

## M1 (major, *derived*): a landing ends the hold while another writer still waits, the likely remaining re-dial

`landing` sets `pageHolds = false` on any `at` notice, also a progress notice (every 64 KiB) of a second envelope
already placed while the first writer still waits. After that envelope ends, no notice comes until the page gives a
place back; `placeGivenBack` then returns early (`pageHolds` is already false) without refreshing `lastByteAt`. A
decode 5 s late leaves that gap over `stallMs` (3 s): one re-dial, as in the fixed visit with 2 dials, whose cause the
row left open. Mutating the line away (`landing` keeping the hold) fails no clause on either link: it is untested.

## M2 (major): a give-back ending the hold is untested

Mutant M5 (`placeGivenBack` neither clearing `pageHolds` nor refreshing `lastByteAt`) passes both links' clauses; the
row named it as not covered. With B1's form it is the only way the hold ends, so it needs its clause. Also
`portLink`'s own `giveBack(at)` for a frame no one wants (`app-session.ts` `placed`) bypasses `placeGivenBack`.

## m1 (minor, wording)

The fixed 1-dial visit wrote 73 722 108 bytes into the ring for 67 812 891 told whole in the others (1.11 sent for
each byte needed on one dial): the page says the 0.1–0.2 is open; worth naming that one visit re-sent about 5.9 MB
without a counted handshake (a re-ask on the same connection, or a re-dial the ClientHello count misses: not read).

## Verdict

Not ready to merge: B1, M1, M2 go to PAGE-REDIALS-ON-A-FULL-MEMORY-FIX and its review (appended to the queue file).
The measured part (the defect, its size, the fix's effect on this fixture) stands as written.
