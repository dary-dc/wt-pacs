# ONE-DOWNLOADER-REVIEW: findings

Reviewed 2026-12-22, blind (this session wrote none of it): `docs/client/evidence/one-downloader.md`, the Open paragraph of
`docs/client/design.md` and the owed run in `docs/lines/client.md`, on `claude/one-downloader` `0166a665e` (PR 672, draft,
into `claude/release-v0`). Nothing built or run by the page, nor here. Every quote and number traced at the commit the page
names: `524e57ed0` (the product, WIRE, ARCHITECTURE, api-v0 §6, deploy), `050087d5b` (`exact-behind-fill.md`), `ecc286040`
(the pause measurement's predictions), `6941f78f6` (`lab/exact-race`), `823a5b45f` (the lazy exact decoder).

## What holds (read)

* WIRE §Naming the series, §The envelope, §Media streams, the WebSocket mapping's "one ordered stream", the 16-per-address
  admission: each quote found at `524e57ed0` (WIRE:257, :91, :100, :405, :352).
* Two addresses are the `pair` profile's, and with `EVERY_SERIES=1` one `--root` server serves every series
  (`deploy/server-start.sh:22-28`; deploy/README §Several series: "An AV1 view's exact and level series are served by the
  same server").
* `downloader.js`: 963 lines; 51 top-level `let`/`const` in lines 9-97 (65 in the file); `queue = { ask: [], fill: [] }` at :67.
  `view.js` `connectExact`'s comment quoted exactly. `viewer.js` dials the exact series at the pair's check (:111, :360-375),
  so (c)'s move is about 10 lines (read).
* The link ceiling's 2 624 / 2 318 ms against 931 / 1 001, ×2.3-2.8, ×1.3-1.45; BBR's standing queue 27-294 ms; DEEP18 46 ms,
  800 ms; CLEAN 2 ms, ~0.04 s queue; CLEAN's excess ≤ 170 ms; "zero once D ≥ F": all as quoted. (c)'s arithmetic recomputed:
  2 × (46 + 27) = 146 ms, 2 × (46 + 294) = 680 ms, 2 × (46 + 800) = 1 692 ms, 2 × (2 + 27…40) = 58-84 ms (derived).
* api-v0 §6: C −39 to −50 % (first press during a download, clean), +28 % / +32 % under 1 % loss, the row's six loss cells
  +28 to +61 %; D4 "keep A (two downloaders) for V0". S2, S3, S6 quoted as `exact-behind-fill.md` §6 has them.
* The trial is runnable as named: the relay takes the server's `TransportTuning` (`lab/exact-race/src/main.rs`), whose
  `--congestion` offers `bbr` at `6941f78f6`.
* Labels: theory, derived, read and measured kept apart; the verdict marked provisional on the pause measurement, as the
  brief's "build on them" asks. Nothing outside the brief changed (three docs files).

## The advocates (one per option, at its best, against the page)

* **(a) one worker, two sessions.** Its best case would be a shared decoder or a cheaper pause. Neither exists: the
  optimal-quality views are AV1 through WebCodecs (`client/README.md`:202-205) and the exact series HTJ2K through OpenJPH
  (`viewer.js` `connectExact`, `decoder: await builds.openjph`), so no pool is shared; the pause is already one message
  from the view worker to its downloader (`claude/exact-pauses-fill` `controller.js:136-138`, `consumer.js:233-234`). The
  page's (a) stands at its best.
* **(b) one session naming the series.** At its best except the WebSocket row: see m4.
* **(c) the second session on the first press.** Below its best: B1, m1.
* **(d) today.** Fairly stated.

## Blocker

**B1. The exact decoder is not lazy today; the page says it is, and (c)'s gain is understated by it.** §2's memory row, (c):
"its decoder is already lazy under `decodersAtStart: false` (the lazy exact decoder's run, measured 4.3 MB less,
`claude/idle-decoders` `823a5b45f`)"; §4: "The lazy exact decoder (`claude/idle-decoders`) took what (c) offers that is cheap,
the idle decoder, and left the session." Read: `decodersAtStart` occurs nowhere in `client/` at `524e57ed0`; `823a5b45f` is
not an ancestor of `524e57ed0`; there it is a lab setting ("Lab settings `decodersAtStart: false` and `idleDecoderMs`",
`downloader.js:65`) and its own design line says "both proposed as the default, not made" (`docs/client/design.md`:199-200
at `823a5b45f`). So today the exact downloader starts its decoder at the pair's check, and (c) would also spare a
reader who never presses that decoder (4.3 MB on `dbts_a1`, loopback, measured on that branch), beside the worker and the
session. The verdict on (c) rests on the dial, not on memory, so it may stand, but the page states the product wrongly and
gives (c) less than it offers. *Fix:* correct both sentences in place (dated), say what (c) saves today and what the lazy
decoder would take of it if made the default, and recheck the design.md line's "give the reader nothing".

## Minor

* **m1. (c)'s best variant is not considered.** Opening the exact session at the earlier of the view's fill ending and the
  first press keeps (c)'s saving for a reader who leaves or never presses, and puts no dial on a press after the fill; only
  a press during the fill pays the dial, as in (c) (theory). Name it, and keep or drop it on the same reasoning.
* **m2. J (pooling) is closed on a reason that covers one deployment only.** The page: "`serverCertificateHashes` 'cannot be
  used with allowPooling', S3". That binds a hash-pinned certificate; a trusted certificate under `EVERY_SERIES` (one origin,
  the page's own row 2) would not use the hashes. The repository already holds the source that closes J in Chromium either way:
  `docs/transport/evidence/connection-migration.md` (Chrome's platform-status entry: WebTransport does not use socket pooling).
  Cite it; the verdict is unchanged.
* **m3. S5 is cited for a claim it does not make.** "which it cannot across sessions (S5: '… within a WebTransport session')":
  S5 is about signalling inside one session. That the server cannot rank across today's two sessions follows from their being
  two connections, and S6's own scope ("buffered on that connection; nothing else", as `exact-behind-fill.md` §6 notes it).
* **m4. (b)'s WebSocket row puts it below its best.** "worse by theory: one socket … today it has its own socket". A (b)
  that names the series per ask can still open a socket a series on the fallback (the WebSocket's URL names the series
  today, WIRE §The WebSocket mapping), so the fallback is unchanged, not worse; or say why one socket would be forced.
* **m5. The smallest trial omits a port and a flag.** C is on `claude/exact-race-run` (not in `claude/release-v0`); running it
  against "A with the pause measurement's adopted arm" needs C on a tree carrying that arm (`claude/exact-pauses-fill`), and
  "under BBR" needs the relay's own `--congestion bbr` (its browser-facing connection) beside the servers'. Name both, so the
  re-run cannot silently time C under another controller.

## Nits

* **n1.** The Result's "51 module-level bindings" is lines 9-97's count; the file has 65.
* **n2.** api-v0's D4 row gives "+28 to +116 %" under loss, its §6 table +28 to +61 %; the page quotes the table. The
  inconsistency is api-v0's, not this page's; worth a line to whoever owns api-v0.

## Verdict

One blocker (B1). ONE-DOWNLOADER-FIX and ONE-DOWNLOADER-FIX-REVIEW appended. Not merged.
