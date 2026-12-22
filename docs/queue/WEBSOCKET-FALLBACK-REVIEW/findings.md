# WEBSOCKET-FALLBACK-REVIEW: findings on PR 650 (`claude/websocket-fallback-build` 3c3a66c82)

Blind review (this session wrote none of the work), 2026-12-22. Brief: §Reviews; look for a reader moved to the WebSocket
for no reason, and for how they come back.

## What was rerun

* `node client/transport/downloader.test.mjs` at 3c3a66c82: ok.
* The viewer's fallback check (`client/viewer/fallback-check.mjs`, after `client/transport/ts/build.sh`): 11 of 11 ok,
  the same carriers as the PR's rows; first picture UDP swallowed 4 204 ms (PR: 4 148 ms). Rows:
  `rerun-fallback-check-3c3a66c82.txt`. Fixture: headless Chromium (Playwright's), loopback, the PR's relays, 40 x 38 KB
  HTJ2K frames, one run a case; behaviour, not a reader's time.
* Mutants redone, 9 by hand on `downloader.js`: 8 caught (the memory on every dial, a fallback on any error, the host
  never forgotten, never expiring, expiring at once, C off, no way back, a frame timeout not proof); **1 survives**
  (m1).
* C reverts alone: `git revert --no-commit 0e309fc54` on the tip applies cleanly and the downloader tests pass.
* Not run here: the full gate and the contract stop at the missing WASM package (`client/transport/wasm/pkg/`, no
  wasm-pack in this container; log `gate.log`), as in the PR; `comment_budget.sh` ok; the contract's runner refuses to run
  the TS implementations alone without it.
* Outside the brief: nothing. `lab/viewer/levers.js` posts `overWebSocket`; `scripts/gate.sh` renames a step; the
  absence lists and `build.sh` drop `race-session.js`. Simpler form: B and C are already the smallest shape the design
  names (+74 −48 product lines); none found smaller.

## B1 (blocker): a network that is down for 3 s or more when a page opens moves the reader to the WebSocket for a day

The brief: "a network change (it must not move a healthy reader to the WebSocket for a day)". `dialEither` remembers
the host whenever the page's first WebTransport dial ends `unreached` and the WebSocket dial right after it succeeds.
On a real network that is briefly down, both handshakes wait (lost packets are resent), and TCP comes back as soon as
the network does; QUIC's handshake has by then backed off past Chromium's ~4 s timeout.

**Measured** (`blip-check.mjs`, rows `blip-at-open-3c3a66c82.txt`): the PR's check with its TCP relay changed to *hold*
a connection while down (a dropped SYN's stand-in) instead of refusing it; both paths down from the navigation for
*D* ms, then up; the next page in the same browser context. Two rounds of *D* in order 0, 1 000 … 8 000 ms:

| *D* (ms) | this page | next page |
|---|---|---|
| 0, 1 000, 2 000 | WebTransport (first picture 2.3 s at 1–2 s) | WebTransport |
| 3 000, 3 500, 4 000, 4 500, 5 000, 6 000, 8 000 | WebSocket | **WebSocket (remembered)** |

20 of 20 rows as tabled. Fixture limits: loopback, headless Chromium, the relays add no delay; a held connection
accepts the SYN at once, where a real dropped SYN is resent at about 1, 3, 7 s (so on a real link the WebSocket opens
later, still inside the 4 s–*D* window in most of these cases: **theory**); not a phone, no `change` event, no new
address. What the PR's check misses: its relays *refuse* TCP while down, which is a server down, not a network down, so
its "both down" and "outage" cases never let the WebSocket win.

Who meets it (**theory**, no rate known): a laptop opened from sleep and a study clicked before the Wi-Fi is back, a
phone in a lift or between networks, a page opened in a tunnel. The design's §B named this cost ("a moment's loss of the
network while TCP came back first"), and the brief then ruled it out.

Fix: WEBSOCKET-FALLBACK-FIX.

## m1: the `!idle` guard in `lost()` has no test

Mutant `if (proved && cfg.fallback …)` (an idle network change, `cfg.networkChange === "redial"`, moves the page to the
WebSocket) survives `downloader.test.mjs`. Lab-only lever today; a one-line assertion on the carrier in the existing
"a network change: … idle too" test closes it.

## m2: C moves a reader for the rest of the page on any 3 s of silence

`lost(true)` cannot tell Safari's stall from a handover, a screen lock or a server stall; the page then finishes on the
WebSocket (unremembered). The design's §C accepted this for a page (**theory**, no rate). The PR's "outage mid-fill"
check ends on WebTransport only because its relay refuses TCP: the WebSocket re-dial fails at once and the WebTransport
dial behind it outlasts the 5 s outage (**derived** from `dialEither` and the relay; with held TCP it would end on the
WebSocket, not run). No fix asked; the evidence page's §Built should not cite that case as a network change kept on
WebTransport. Carried into the fix row as a wording item.

## How a reader comes back (the brief's second question)

Read from the code and measured by the PR's check: a remembered host is dialled over the WebSocket first for 24 h
from the first failure (not refreshed by later pages), and comes back to WebTransport only when the day ends or when
its WebSocket dial fails and WebTransport's succeeds (then forgotten; unit-tested, mutant caught). A reader who leaves
the blocking network stays on the WebSocket for the rest of the day (PR row "remembered for the day even once UDP
passes"). The design chose the day; B1's fix gives a cheaper way back at no extra code if the same probe also runs on a
remembered page.

## Verdict

Not ready to merge: B1. Fix rows WEBSOCKET-FALLBACK-FIX and WEBSOCKET-FALLBACK-FIX-REVIEW appended to
`docs/queue-measure-2026-12-22.md`.

## In plain words

The automatic switch works as the PR says in every case it tested, and I got the same results. But its test treated
"the network is down" as "the server says no", which it is not. When a reader's network is down for three seconds or
more just as they open a study (a laptop waking up, a phone between networks), the viewer switches to the backup
connection and then keeps using it for a whole day, even though nothing was wrong with the fast one. The fix is small:
before remembering the switch, try the fast connection once more in the background, and remember only if it fails
again.
