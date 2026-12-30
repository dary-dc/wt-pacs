# LIST-ONLY-MESSAGE-REVIEW: findings

Blind review, 2026-12-30, of `docs/queue/LIST-ONLY-MESSAGE/page.md` (ledger `a0ee8ac1b2`), by a session that wrote
none of it, against its brief and plan in `docs/queue-list-2026-12-30.md` and the code it cites at `claude/ordered-list`
`36a13101a6`. Reading and theory only, like the page: nothing built or run. Fixtures: the code at that one commit, and
the pages it cites (`ORDERED-LIST-LEANER/page.md`, `docs/WIRE.md` §The list, `exact-frames-as-further-indexes.md`).

## What holds (read)

* **A failed decode is withheld, not listed again** (read): the worker's `failed` on a keyframe, or on a frame of a
  group already regrouped, goes `uncached` (keep-ahead only) or `fail(index, reason)` with `lost` false
  (`downloader.js` l. 918–923); the controller's `refused` with `lost` false calls `store.withhold`
  (`controller.js` l. 483–495), and `store.js` l. 20 says "never asked again". So the page's correction of
  `ORDERED-LIST-LEANER/page.md` §1 row 1 ("next move lists it") is right. A failed exact check likewise
  (`#failedCheck`, l. 499–510).
* **Not asking again stalls, then moves to the WebSocket** (read): a frame the server's bit skips stays in `wanted`,
  `anythingOwed` holds, `watch` fires `lost(true)` after `stallMs` 3 000 ms of no byte, and `lost` moves the page to
  the WebSocket with no network change and `fallback` set (l. 654–676). "At least 3 s" holds as a lower bound: the
  quiet is counted from the last byte of any frame, so it starts only once the others have landed.
* **The server's bit and the asks** (read): `written` is set in `Planner::next` for every frame served, `list_step`
  passes it, `Command::Frame` is served whatever it says (`planner.rs` l. 109–170); `ASKS_AHEAD` 8, `Next::Tiles`,
  `exact_room`, `exact_write_ended` are where the page puts them. The control stream is one ordered stream on both
  carriers (`session.ts` `controlWriter`, `ws-session.ts`), so a `forget` cannot be overtaken by a later `want`.
* **The ways' figures** as cited: 13 to 95 frames twice for bits cleared on acknowledgement (LEANER l. 42), ≈ 210 lines
  for `stream_frames` and `end_stream` (LEANER §3), 41–205 ms behind a blocked write (`exact-frames-as-further-indexes.md`
  l. 30); 256 MiB / 1.64 MiB = 156, / 200 kB = 1 342, / 20 kB = 13 422 (derived, recomputed). D's 0.8 MB is 8 × 100 kB.
* **C's "twice? no"** (theory, checked): a frame named in `forget` only after it landed cannot be on its way, the control
  stream is ordered, and a later list without the name passes the bit the frame's new write sets. It holds **given** the
  page knows which frames landed in this connection, which is B1.

## B1 · The page's state under C and C′ drops what decides when to forget (blocker)

§2 row C says the page remembers "the frames forgotten and not landed again (it replaces `landedHere`)", and §3 gives
the page under C′ as "records, `wanted`, `listSent`, the frames forgotten and not landed again". But the rule (§4: "a
frame the page received in this connection and needs again is named once") needs the frames **landed in this
connection**: without that set the page cannot tell a frame it let go from one on its way (a frame dropped from a list
keeps its record and may still land, `sendList` l. 619) or one never written. Built as the page states it, the page
either never names the frame (it stalls 3 s and moves to the WebSocket, §1) or names one on its way (written twice,
`again`'s double). Read: today's `sendList` (l. 614–615) already does what C needs with `landedHere` alone, deleting a
frame from it when it is asked back and adding it on landing (`arrived`, l. 255–256); "forgotten and not landed again"
is then `landedHere`'s complement and needs no set of its own.
*Fix:* row C, §3's page row and §4 say `landedHere` stays and is the page's only new state for `forget` (a frame is
named once when it is in `landedHere` and wanted back, and leaves it then); the extra set is struck. Nothing else in
the line estimate moves (`landedHere` was not counted among the lines that go).

## m1 · The exact decoder's loss is a case the table leaves out

`replace` on the exact decoder fails its held frames with `lost` true (l. 790–793), not `again`; the controller then
asks the slice again after `#retryMs` (`controller.js` `#askExactAhead`, the "lossless: …; asked again" path). Those
frames landed in this connection, so under C′ they need `forget` too. The general rule covers them; §1's table should
name the row so the build does not miss it.

## m2 · The transport contract and the telemetry wrapper are missing from what moves

`client/contract/clauses.ts` (with `refusals.html` and `ask-during-fill.html`), run by the gate as "client: transport
contract (every implementation)", states the transport through `requestFrame` and its refusals; `client/telemetry/
wrap-session.ts` stamps `requestFrame` and `fillFrames` for `lab/harness`. Under C′ both are rewritten for `want`, and
the contract's per-frame refusal is the one §4 gives up. §2 *Others found* and §4's list should name them beside the lab
harnesses and the WASM client.

## m3 · `forget` is the `again` field taken out the same day, under a rule; say so

`docs/WIRE.md` §The list: "**Removed 2026-12-30:** `again`, a field of `want` naming frames to write once more". C puts
back a field of `want` naming frames to write once more; what differs is the rule that it names a frame once, after it
landed, which is what removes the double LEANER §1 row 2 found. The page cites only "`again`'s double". Row C and the
owner's paragraph should say plainly that the proposal restores that field with the once-after-landing rule, and why
it no longer doubles.

## Verdict

The answer (the list can be the only message) and the proposal C′ stand on the reading; B1 is a wording of the state
that a build would follow into a frame never or twice, and m1–m3 are omissions. Fix rows appended:
LIST-ONLY-MESSAGE-FIX and LIST-ONLY-MESSAGE-FIX-REVIEW. No row here waits on LIST-ONLY-MESSAGE, so no needs change.

## For the owner

The page's yes holds: the list can be the only message, and the reasons are right when checked against the code. One
thing in it is wrong in a way that matters for whoever builds it: to know when to tell the server "forget this frame",
the page must remember which frames it has received on this connection, and the page says that memory goes. It must
stay; it is all that is needed. Three smaller gaps: the lossless decoder dying is one more case that needs "forget";
the transport's own test contract and a telemetry wrapper speak the old message and must move too; and "forget" is the
field removed earlier today under a stricter rule, which the page should say outright. A short fix row corrects the
page; nothing is built.
