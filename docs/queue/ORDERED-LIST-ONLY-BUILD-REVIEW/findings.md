# ORDERED-LIST-ONLY-BUILD-REVIEW: findings

2026-12-31, blind (this session wrote none of the work), §Reviews of `queue-measure-2026-12-22.md`, against
ORDERED-LIST-ONLY-BUILD's brief and plan, `LIST-DESIGN/page.md` §4 (draft 9) and `LIST-NEVER-TWICE/page.md` §5 A.
Reviewed: `claude/ordered-list-only` at `443468ed25` (PR 1110, draft, into `claude/release-v0`), diffed against
`claude/ordered-list` `2b7c5af0da`. Labels: **checked** (run here), **read** (code at that commit), **theory**.

**Verdict: fix rows** (ORDERED-LIST-ONLY-BUILD-FIX and its review). The design holds as built: the server loop is
§4's loop and §5 A's place, line for line (read); the faults below are one in the build and one in what it left red.

## Blockers

**B1. An opening ask that names the exact entry is dropped, and the press then waits for a re-dial (checked).**
`server.rs` `parse_opening_ask` checks the address's list against `store.frame_count()`, the view's frames only
(`server.rs:427`, `websocket.rs:279`); an entry `≥ N` (the exact file's) makes it `None`, silently. The page puts the
exact entry in the list like any other (`downloader.js` `listed()`, `named` first) and lets a one-range list ride the
dial (`dialOnce`), then records that list as sent (`listSent`), so `serveWant` → `sendList` finds it unchanged and
sends nothing. Server and page then both wait; the stall watch re-dials, the next dial carries the same list, and it is
dropped again, with the watch's wait doubling, until the reader moves. Reached when a dial (first or a resume) happens
with the list one range that holds an exact entry: the exact frame alone (the window all held, the press waiting), or
`[N, N−1, …]` at the series' end. *Checked:* a server test, `b1-test.patch` here: `PAIRED&ask=list:5-3` (view 0–3,
exact 4–6) serves nothing in 5 s; the same test with `list:3-1` is served; checking against view + exact makes it pass.
*Simplest form:* the opening checked where the session's entries are known, once: `parse_opening_ask` only parses, and
`Sessions::serve` hands it to `arrive`, which already checks every list against view + exact; the separate check goes.
A test as the patch's, on WebTransport and WebSocket, mutated.

**B2. The branch's product gate, its image and the page's browser checks cannot run (checked: CI, and here).** The WASM
client is a product client, not a lab one: the viewer offers it (`client/viewer/head.js`, `client=wasm`), the image
builds it (`deploy/Containerfile`, stage `wasm`), and the browser contract requires its `pkg/` built and newer than
`common/` (`client/contract/browser_env.sh` `require_transport_wasm`). It no longer compiles (`transport-wasm`:
`FodMsg::RequestFrame`, `StreamFrames`, `EndStream` gone). So CI's run 53030605020 on `443468ed25` fails `gate
(product)` and `deploy` as well as native and lab (read: the jobs' logs, the same three errors), and the gate here
stops at its prerequisite. The build's page says only "CI's native and lab parts fail" and reports the browser contract
(`dispatch` 279/279, `downloader` 40/40) as run, which its own branch cannot build the prerequisite for: not
reproducible here. *Simplest form:* the WASM session speaks `want {order, forget}` as the TS session does
(`want(order, forget, onFrame, onError)`), `request_frame`, `fill_frames`, `end_stream` and its `fill:` opening go,
`session-adapter.js` follows; the product gate green on CI with the browser contract over `wasm` too. The native client
and the lab's harnesses stay as the build's page lists them (not the product page; the brief asks only that they be named).

## Minors (for the fix row)

* **m1. The opening's frame failure marks nothing tested (checked: mutant survives).** In `dialOnce`, dropping
  `hadHere.add(i)` from the opening's `onError` leaves `downloader.test.mjs` green. The handler is a copy of
  `sendList`'s; one handler for both, and a test that kills the mutant.
* **m2. A frame that fails on its way while not in the newest list is never marked had (read; theory).**
  `frame-session.ts` `failFrame` calls `onError` only for a frame pending in the newest list, and the downloader's
  `onError` returns before `hadHere.add` when the frame is not `wanted`. A frame written under an older list, cut short
  on a live connection and named again later, is then listed without `forget`: the server holds its bit, nothing comes,
  and the stall watch re-dials. Rare (a stream cut short on a live connection), but it is §5 A's "failed on its way" rule.
  Simplest: report every failed frame, and mark it had before the `wanted` check.
* **m3. `sendList` takes the `forget` frames out of `hadHere` before its unchanged-list return.** Not reachable today
  (a frame in `hadHere` is never in `wanted`, read), but the order would lose a `forget` the day it is; take them out
  after the return.
* **m4. The build's page corrected in place:** CI's failing jobs as they are (B2), and how the browser contract was run.

## What was rerun (checked, in this container)

* `cargo test -p series-server`: 204 passed, 4 ignored (the build's count). `ts/build.sh` rebuilt `session.js` to its pin.
* `node`: `ts/test/run.mjs`, `telemetry/test/run.mjs` and `session.mjs`, `downloader.test.mjs`, `ask-order.test.mjs`,
  `view/window.test.mjs`, `contract/run.mjs` (121/121 over 2 implementations): all pass.
* Mutants redone on `newest_list.rs`: the mark never set (the tests hang: caught), `after` the frame itself (3 fail),
  a refused list accepted silently (6), duplicates kept (1), the length check off (1). On the page: landing not had,
  failure not had, `hadHere` kept across connections (both places), `forget` not taken out: each caught; the opening's
  `onError` not marking: survives (m1).
* `scripts/gate.sh --quick --brief`: stops at the prerequisite (no WASM `pkg/`; it cannot be built from this branch: B2),
  `gate.log` here. Browser steps not run. Not timed; no lab host, phone or real link.

## Looked for and found sound (read)

The place: `forget` applied on arrival under the lock, never when the loop reads; a newer list replaces the old whole;
the first unwritten entry marked before the write; `after` the next unwritten for the read path. The loop: L
(`SHALLOW_SEND_BUFFER`, 64 KiB) on the QUIC send buffer, W 4 MiB as quinn's send window; ranks one below the last
written; the exact band as `LIST-ONLY-MESSAGE` §4 places it. The page: `hadHere` is §5 A's `let_go` (landing and
failure add, a new connection clears, the first list naming one carries it once). Nothing outside the brief changed but
the docs that named the removed messages.

## Fixtures and limits

Server tests over quinn on loopback; the model's pretend link; the page in Node against stand-in sessions; CI's logs read,
not rerun. No browser here (B2), nothing timed. B1's reach on a real visit (how often a dial carries a one-range list
with the exact entry) is not counted.
