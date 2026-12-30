# The list as the only message that asks for frames

2026-12-30, LIST-ONLY-MESSAGE, read on `claude/ordered-list` `36a13101a6` (PR 1101). Spec: `LIST-DESIGN/page.md`; the
cases from `ORDERED-LIST-LEANER/page.md` §1 and §3. Nothing built, nothing run.
*Corrected 2026-12-30 (LIST-ONLY-MESSAGE-FIX), from `LIST-ONLY-MESSAGE-REVIEW/findings.md` B1 and m1–m3:* the page's
state for `forget` is `landedHere`, kept (row C, §3, §4); the exact decoder's loss added to §1; the transport contract
and the telemetry wrapper added to what moves (§2, §4); `forget` named as the `again` field restored under a rule (row C,
*For the owner*). Nothing else changed.
*Question, one (the owner, 12-30):* can the list be the only message that asks for frames, and what is the simplest way
for the cases it does not cover today? Labels: **read** (in code, at that commit), **derived** (arithmetic on what is
cited), **theory**. No claim here is measured.

## 1 · The cases, how often, and what the reader sees if nothing is asked again

**What "nothing asked again" does (read).** A frame the page lists after it landed is skipped by the server, whose bit is
set (`planner.rs` `list_step`). It stays in `wanted`, so it is owed (`anythingOwed`), and once no byte has come for
`stallMs` (3 000 ms) the downloader takes the session for dead (`watch` → `lost(true)`): it re-dials, and with no network
change and `fallback` on it moves the page to the WebSocket (`lost`, "Safari's stalled WebTransport"). The new connection
has no bits, so the frame comes. **So a frame never written costs the reader at least 3 s on that frame and a carrier
change**, not a missing picture (derived from the read). A frame the view no longer wants is never noticed.

| case | where, read | how often | needs the server's bytes again? |
| --- | --- | --- | --- |
| a failed decode of a keyframe, a G 1 frame or an exact frame | worker `failed` → `fail` (not lost) → the controller's `refused` → `store.withhold`: "never asked again" for the session; an exact frame's failed check likewise (`#failedCheck`) | theory: bytes that arrived whole over QUIC or TLS are the bytes stored, so a failure is the data's or the decoder's, and asking again gives the same bytes | **no**: withheld, never asked. *Corrects* `ORDERED-LIST-LEANER/page.md` §1 row 1, which says the next move lists it |
| a failed decode inside a group, or a dead or hung decoder | `failed` on a non-key frame → `replace`; a crash, `onmessageerror`, `undelivered`, the 10 s deadline → `replace` → `again` (at most `ATTEMPTS` = 2) → `bytesAgain`: the cache, else the wire; `fromKeyframe` also asks the group's earlier frames no record holds | not known in the product; seen in tests (`what-the-page-shows-on-failure.md`). At most the frames the decoder held (`perDecoder` 2) and up to G − 1 frames before them | only with no kept copy |
| the exact decoder lost (crashed, hung, undelivered) | `replace` on `exact.decoder` → `fail(i, reason, true)` for each held frame (`downloader.js` l. 790–793), not `again`; the controller's `#wait` names the slice "lossless: …; asked again" and asks it again after `#retryMs` while near (`controller.js` l. 467–470, `#askExactAhead` l. 424) | not known in the product; at most the frames the exact decoder held | **yes**: the frames landed in this connection, so under C′ they are named in `forget` like rows 2, 4 and 5 |
| a kept copy refused (gone, wrong digest), a kept keyframe whose decode failed (keep-ahead) | `read` → `toWire`; `uncached` → `toWire` | theory: rare; an unpersisted store evicted under storage pressure, or a corrupt disk | **yes**: the device's copy is what was lost |
| no store, or a full one | `cache.js` `remember`: OPFS refused keeps 256 MiB in memory and nothing past it | every return past the memory window in a Firefox or Safari private window or a `nonPersistent` web view (`cache-in-opfs.md`, sourced there); 256 MiB is 156 frames of 1.64 MB, 1 340 to 13 400 at the model's 20 to 200 kB (derived) | **yes**, the common case |
| a stream the page stopped (an envelope it could not read) | `pumpFramedStream` → `failWaiter` → `fail`; the server counts the frame served (WIRE.md §FoD messages), so its bit is set, and `arrived` never ran, so the page lists it, never asks it | by reading only on a server framing bug | yes; under any way below it would come back the same |
| an exact frame (`askExact`) | entry `n + i` of the same series (`exact-frames-as-further-indexes.md`), asked by `request_frame`, ranked in its own band, written out of the loop up to `ASKS_AHEAD` unacknowledged (`link.rs` `exact_room`) | each lossless press | not a re-ask: a first ask outside the view's want |
| the WebSocket | the same planner and bits (WIRE.md §The list); one ordered stream, so no rank | the fallback carrier | as QUIC: the same cases, the same ways |

**So two things need a way (read, derived):** frames whose bytes the page let go or the device lost (rows 2 to 5; row 5
is the common one), and the exact frame. A failed decode needs none.

## 2 · The ways

| way | on the wire | the server remembers | the page remembers | twice? | never? | lines (about, by function on `36a13101a6`) |
| --- | --- | --- | --- | --- | --- | --- |
| **A.** `request_frame` stays (today's build) | `want`, `request_frame` | the bits, the newest list, asks in hand (`ASKS_AHEAD` 8), the ask and exact bands, the exact writes | `landedHere`, `onWire`, a waiter and a 15 s timer an ask (`frame-session.ts`) | no (read: LEANER's tests) | no | 0; with `stream_frames` and `end_stream` gone, −210 (LEANER §3) |
| **B.** the bit cleared once QUIC acknowledges the frame | `want` | the bits, cleared by an acknowledgement reaper | nothing more | **yes**: a list sent before a frame landed reaches the server after its acknowledgement and writes it again; 13 to 95 frames twice in the model's cells (LIST-TWO-GAINS, cited in LEANER §3) | no | server +40 (the reaper LEANER removed); the WebSocket has no per-frame acknowledgement, so it keeps the bits for good |
| **C.** the list says it: `{"op":"want","order":[…],"forget":[f,…]}`; the server clears `forget`'s bits, then takes the order | `want` only | the bits, the newest list | `landedHere`, kept, and no other set: a frame is named in `forget` once, when it is in `landedHere` and wanted back, and leaves it then; it enters again when it lands (today's `sendList` l. 614–615 and `arrived` l. 255–256 do this for `request_frame`) | no, if a frame is forgotten once a landing (it cannot be on its way: it landed); restating it on the next list while it is on its way would write it twice. `forget` restores the `again` field of `want` removed on 12-30 (WIRE.md §The list l. 269); `again` doubled (LEANER §1 row 2) because it could name a frame still on its way, and the once-after-landing rule, which `landedHere` enforces, is what takes that away | no: the forgotten frame is written at its place in the order, or when a later list names it | page: `ask` (26), `requestOnce` and `onWire` (10), `askFor` (12), `promote` (9) go, `toWire` and `askExact` shrink to "forget and list"; TS: `requestFrame`, `armWaiter` and the waiters (≈ 45) go; server: `Command::Frame`, asks in hand, `asks_ahead`, `push`, `Next::Tiles`, the ask band (≈ 60 of `decide` and `link.rs`); + `forget` in `fod`, `wire.ts`, the planner (≈ 10) |
| **C′.** C, and the exact frame as an entry `n + i` of the order, its stream ranked in the exact band by its index, as today | `want` only | as C | as C, and the exact slice placed first in the list while owed | as C | as C | as C, and `exact_room`, `exact_write_ended`, the exact writes out of the loop (≈ 30 server) go; the controller's `#fetchExact` asks through the list |
| **D.** the page keeps the bytes until the frame is safe, and decodes them again | as today | as today | a copy of each coded frame of a decoder's group until the group is decoded or left: G × the frame, ≈ 0.8 MB a decoder at G 8 and 100 kB (derived) | no | no, for the decoder rows only: it cannot cover no store or a lost copy, where the bytes are what is gone | +15 page; a copy a frame before the transfer to the worker (theory: CPU, not measured) |
| **E.** a new connection, which forgets everything | `want` and a dial | nothing between connections | when to dial | **yes**: the frames on their way in the old connection are listed again in the new | no | page: a dial where an ask was; costs a handshake and the slow start a return, so it serves only the rare rows; today's stall already does it, 3 s late (§1) |
| **F.** the exact frame as an address of its own (a second connection to the exact series) | two connections | as today, twice | two downloaders | no | no | the design E replaced (`exact-frames-as-further-indexes.md`: one connection, the owner's 12-23 goal) |

**What each gives up (theory unless marked).** A keeps two ways of asking and the cost LEANER found: an asked frame ranks
above every list frame, so with no store a window of seen and unseen frames gets the seen ones first. B sends frames
twice. C moves a forgotten frame to its place in the list, which removes A's cost; it gives up a per-frame refusal (a
`forget` past the series is refused with the list, whole) and the per-ask 15 s timeout (the 3 s stall is the only one,
as for every listed frame now). C′ also gives up the planner's read-ahead for asks (`Next::Tiles` names up to 8 upcoming
asks for `TILE_SLOTS` reads at once; a list names one next frame) and the exact write out of the loop: an exact frame's
write may wait for send-window room in the loop where today it is spawned. Under `--shallow-send-buffer` an ask already
waits for the same limit (WIRE.md §The list), so the press should tie; without it, the trial's premise of 41 to 205 ms
behind a blocked write (`exact-frames-as-further-indexes.md`) is what to measure. D removes the wire from the decoder
rows only, at a copy a frame. E and F are worse than A on the common row.

**Others found.** The *wider* and *whole series* keep part runs on `stream_frames` (LEANER §3): under C′ it is either list
entries past the window, or gone (WIDER-AND-WHOLE-WORTH's question). The lab's harnesses (`lab/window-harness`,
`lab/switch-client`) and the WASM client (`client/transport/wasm`, which has no `want` at all, read) speak
`request_frame` and `stream_frames`; the page does not use the WASM client (read: `downloader.js` dials the TypeScript
session only). The transport contract (`client/contract/clauses.ts` with `refusals.html` and `ask-during-fill.html`, run
by the gate as "client: transport contract (every implementation)", `scripts/gate.sh` l. 217) states the transport
through `requestFrame` and its per-frame refusal, and `client/telemetry/wrap-session.ts` stamps `requestFrame` and
`fillFrames` for `lab/harness` (read): under C′ both are rewritten for `want`, and the contract's per-frame refusal is
the one §4 gives up. The opening ask `?ask=fill:A-B` reads as the list `[[A,B]]`, so it needs no new form.

## 3 · The end state, *nearby* and *on demand*, with C′ (theory)

| | today's product (`claude/release-v0`) | the list, as built (`claude/ordered-list`) | C′: the list only |
| --- | --- | --- | --- |
| *nearby*, on the wire | the dial's `?ask=fill:A-B`; `stream_frames` for a run, `request_frame` up to `askDepth` (4), `end_stream` | the dial's fill; `want {order}` on each move; `request_frame` for exact frames and frames landed here and wanted back | the dial's fill (read as a list); `want {order, forget}` on each move or each frame to forget; nothing else |
| *on demand* (D 1, K 0), on the wire | `request_frame` for the reader's frame | `want` naming the reader's frame (its want is one frame) | the same `want`: a one-frame list |
| an exact press | `request_frame n+i` | the same | `want` with `n+i` first |
| the server holds | the fill, asks in hand, the ask and exact bands, the exact writes | the same and the bits, the newest list | the bits, the newest list, the fill band's count, the exact band's count |
| the page holds | records, `wanted`, the run's `ended` set, `onWire`, a waiter and a timer an ask | records, `wanted`, `landedHere`, `listSent`, `onWire`, waiters | records, `wanted`, `landedHere`, `listSent` |
| messages that ask | 3 (`stream_frames`, `request_frame`, `end_stream`) | 4 (`want` beside the three) | 1 |

**Lines (derived, by function, not counted from a diff):** C′ with `stream_frames` and `end_stream` gone takes out about
210 (LEANER §3) and, for `request_frame`, about 45 page, 45 TS and 90 server lines, adding about 20: product near −370,
before the keep part's question and the tests that move.

## 4 · Proposal

**C′:** `want {order, forget}` is the only message that asks for frames. A frame the page received in this connection and
needs again is named once in `forget`; the server clears its bit, then takes the order. The page's only state for it is
`landedHere`, kept: a frame is named when it is in it and wanted back, and leaves it then. An exact frame is entry `n + i`,
placed in the order by the page and ranked in the exact band by its index. `request_frame`, `stream_frames` and
`end_stream` leave the wire; the opening ask stays and reads as a one-range list. **It gives up:** a per-frame refusal
and a per-ask timeout; the read-ahead of named asks and the exact write out of the loop (the press to be measured without
the shallow buffer before it is a default); the lab harnesses, the WASM client, the transport contract (`client/contract/`) and `client/telemetry/wrap-session.ts`
until they speak `want`; the keep part,
unless WIDER-AND-WHOLE-WORTH puts it in the list. A decoder lost mid-group costs its group's frames again on a page with
no store, as today.

## For the owner

Yes, the list can be the only message. Reading the page's code, a frame whose decode failed is never asked again (the
page marks it failed for the visit), so that case needs nothing. What does need a way is a frame the page had and let go,
or whose copy on the device went bad, mostly on a phone or browser with no storage (private windows), plus the lossless
frame. The simplest way found is one more field in the list, *forget*: the page names, once, a frame it had and needs
again; the server forgets it has sent it and sends it again in its place in the list. This is the *again* field taken out
earlier today, put back with one rule: a frame is named only once it has arrived on this connection, so it cannot be
named while still on its way, which is what made *again* send frames twice. To keep that rule the page keeps the list of
frames it received on this connection, as it does now. The lossless frame becomes just
another entry of the list, numbered after the view's frames as it already is, and still sent ahead of the view's frames.
Then one message replaces three, and about 370 lines go (an estimate by function, not counted). Asking the server to
forget once acknowledged sends frames twice; opening a new connection costs a handshake and resends what was on its way;
keeping the bytes only helps when a decoder dies. What is given up: a refusal for one bad frame, the per-ask timeout, two
server read and write shortcuts whose cost on the lossless press is not measured, and the lab tools, the transport's test contract and a telemetry wrapper until they are moved.
Nothing was run: this is reading the code at one commit and arithmetic on cited sizes.
