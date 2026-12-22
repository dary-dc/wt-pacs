# ONE-DOWNLOADER-FIX-REVIEW: findings

Reviewed 2026-12-22, blind (this session wrote none of ONE-DOWNLOADER, its review or its fix): `claude/one-downloader`
`0166a665e..e5015c2c8` (PR 672, draft, into `claude/release-v0`), against `docs/queue/ONE-DOWNLOADER-REVIEW/findings.md`.
Docs only; nothing built or run by the fix, nor here. Every hunk of `git diff 0166a665e e5015c2c8` read.

## Closed (each traced at the commit named; read)

* **B1 closed.** §2's (c) memory cell, §3's (c) paragraph, §4's first sentence, the verdict and the plain-prose part now say
  the exact decoder starts at the dial today and the lazy decoder would take its share if made the default. Checked:
  `git grep decodersAtStart 524e57ed0 -- client/` finds nothing; `823a5b45f` is not an ancestor of `524e57ed0`;
  `docs/client/design.md:200` at `823a5b45f`: "both proposed as the default, not made"; the 4.3 MB is
  `idle-decoders.md` E1 at `823a5b45f`, its protocol on `dbts_a1` (measured there). `design.md`'s Open line rechecked:
  "give the reader nothing" now holds for (a) only, (c)'s cost stated as the dial; the correction dated.
* **m1 closed.** The variant (the earlier of the fill's end and the first press) is named, its cases set out (theory),
  and dropped on the press during the fill paying the dial, as (c). The reasoning is (c)'s, as asked.
* **m2 closed.** J now rests on Chrome Platform Status, quoted as `docs/transport/evidence/connection-migration.md` §2 has it
  at `524e57ed0` ("The API does not use cookies, HTTP authentication or socket pooling"); the S3 reading is corrected in
  place; the source is added to §Sources, marked not re-fetched.
* **m3 closed.** S5 dropped for "across sessions"; S6's scope quoted as `docs/design/exact-behind-fill.md:191` has it at
  `050087d5b` ("buffered on that connection; nothing else").
* **m4 closed.** (b)'s WebSocket row: unchanged, a socket a series. Holds: WIRE §The WebSocket mapping serves "one
  WebSocket per session", and `client/transport/ts/ws-session.ts:27` at `524e57ed0` swaps only the scheme, so the path
  that names the series (§Naming the series) is kept. The one-socket case is kept as theory.
* **m5 closed.** The trial and `docs/lines/client.md` name the port onto the pause's tree and the relay's `--congestion bbr`.
  Checked: no `lab/exact-race` on `claude/release-v0` nor on `claude/exact-pauses-fill` `f4faf35c4` (its tip);
  `lab/exact-race/src/main.rs` takes `TransportTuning`, whose `Congestion` is `#[default] CubicRestart` and offers `Bbr`
  (`server/src/transport/tuning.rs:12-23` at `6941f78f6`).
* **Verdict restated**, unchanged in substance, its reason for (c) now the dial; marked provisional as before.
* **Nothing else changed:** three files, every hunk maps to B1 or m1-m5 (the plain-prose paragraph is B1's; §Sources, m2's).
  The review's n1 and n2 were not in the fix's brief and are untouched.

## Nits (none blocks)

* **n1.** m4's parenthesis cites the WebSocket mapping's port row (`https://h:p/` dials `wss://h:p/`), which shows the scheme
  swap, not that the series is named; the series is named by the session URL's path (§Naming the series) and the row's
  "one WebSocket per session". A transport file's `ws_url` (a proxy's) would need a path a series under (b); not a cost today.
* **n2.** Two rewritten lines (§3's m3 paragraph, the plain-prose part) run past the file's wrap width.

## Not run here

The gate: docs only; the fix's own `--quick` stopped at the WASM prerequisite, absent in these containers. The line doc on
`claude/one-downloader` is not touched by this row: a push there would move the commit this review clears; the fix already
dated its line in `docs/lines/client.md`.

ready to merge: claude/one-downloader, e5015c2c8 (not merged; into `claude/release-v0` is the owner's, through PR 672).
