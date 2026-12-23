# WIFI-FIX-CODE-REVIEW: the code of `claude/wifi-loss-websocket-fix` at `d94edcd9b`

Blind (this session wrote none of the work), 2026-12-23. Read: `client/transport/` and `client/viewer/` and their tests,
the diff from `claude/release-emulator-check` (`cf31bcd8d`), against WIFI-LOSS-WEBSOCKET-FIX's brief and
`docs/transport/design.md`'s fallback line. Not read: the emulator run and the documents' results (WIFI-LOSS-WEBSOCKET-FIX-REVIEW's).

**Verdict: code ready: `claude/wifi-loss-websocket-fix`, `d94edcd9b`.** No blocker. One minor with a one-line fix (M1),
appended as its own row so it does not void the running emulator rerun; one design alternative for the owner (D1).

## Fixtures and their limits

This container, node 22.24.0, the fakes of `downloader.test.mjs` (`carriersWorld`: fake carriers, a fake `navigator.connection`,
events dispatched by the test), `ts/test/run.ts` (a fake WebSocket), and headless desktop Chromium 159.0.8154.112 on loopback
for one module-loading check. No phone, no emulator, no Safari: every statement about Safari or Android below is **derived**
from the code, except where marked **measured**, and then it is measured on the fakes only.

## (3) Tests run, mutants redone

At `d94edcd9b`, all green: `ts/build.sh` (`dist/session.js` matches its pin), `ts/test/run.mjs`, `ts/product_test.sh`,
`downloader.test.mjs`, `consumer.test.mjs`, `cache.test.mjs`, `viewer/screen.test.mjs`, `viewer/telemetry.test.mjs`,
`viewer/viewer-names.test.mjs`, `lab/release-on-android/visits_test.py`, `scripts/comment_budget.sh`.
`scripts/gate.sh --quick --no-browser` stops at its prerequisites here (no WASM client package; nothing installed, per the
procedure): `gate.log`. CI's gate on a `claude/release-*` push is the whole gate's run.

Mutants (`mutants.sh`), each killed by the test the fix added:

| mutant | killed by |
|---|---|
| a new connection type not recorded | `aSwitchsSilenceKeepsWebTransport` (change) |
| `offline` not recorded | same (offline) |
| the record not cleared by the next session | same, both cases (`quic,quic,quic,quic`) |
| every `change` counted (an estimate too) | `anEstimateLeavesTheSilenceRule`, both types |
| `lost()` ignores the record | `aSwitchsSilenceKeepsWebTransport`, both |
| `markClosed` dropped from the WebSocket's `onclose` | `aResetWebSocketIsClosedWhenItsCutFrameIsNamed` (`closed=false`) |
| `lastError`'s lost-ask clause dropped | `screen.test.mjs` |
| `<` made `<=` (an error recorded at the moment of showing hidden) | `screen.test.mjs` |
| the lossless look-ahead dropped from `askedAgain` | `screen.test.mjs` |

Untested: `viewer.js`'s one line that fills `errorsWhenShown` (no unit test reaches `viewer.js`; the emulator run and
`fallback-check.mjs` read the status line it feeds).

## (1) Correct?

Probes (`probes.mjs`, appended to a scratch copy of `downloader.test.mjs`; **measured** on the fakes, dials in order):

| case | dials | page ends on |
|---|---|---|
| two changes in one session (wifi → cellular → wifi) | quic, quic, tcp | WebTransport for the switch; a later silence the WebSocket |
| a change during the dial, before `adopt` | quic, tcp | **the WebSocket** (M1) |
| Safari: `offline` during the dial | quic, tcp | **the WebSocket** (M1) |
| Safari: silence with no event (its stall) | quic, tcp | the WebSocket: the stall still moves |
| `offline` and no `online`, the network never back | quic, quic, tcp, quic, tcp, quic, tcp, then failed | nothing; "the session was lost and could not be re-dialled" |
| `offline`, the network back at the third dial | quic, quic, tcp, quic | WebTransport |

* **Safari** has no `navigator.connection` (**derived** from the code: the fix reads it with `?.`). A Wi-Fi change there
  fires `offline` only if every interface goes down (**theory**, not checked on a device). With another network up, no
  event: silence moves the page to the WebSocket, as at the release. With none up, `offline` marks the session and its
  silence re-dials WebTransport. Its stall has no event, so it still moves (probe; `fallback-check.mjs` is the run's).
  Cost on Safari: a stall in a session that saw an `offline` re-dials WebTransport once more before moving, one extra
  stall wait (6 s after the first 3 s, `quietMs` doubles; **derived**).
* **Two changes**: the record is a boolean set by either, cleared by the next session. Right.
* **`offline` with no `online`**: re-dials go to WebTransport; each is unreached, so `dialEither` tries the WebSocket,
  whose module cannot load with the network down; the tries run out and the owed frames fail, as at the release by
  another order. The WebSocket's module is still fetched offline by this path, so the original false error can still be
  raised; (c) clears it once its frame is shown.
* **A failed module fetch is not kept** (**measured**, headless desktop Chromium 159, loopback, the first fetch of a
  worker's dynamic import reset, `module-retry/`): the next `import()` of the same URL fetched again and loaded. So the
  WebSocket's module failing offline does not disable the fallback for the page. Android Chrome and Safari not checked.
* **The truncation fix** (`markClosed` in the WebSocket's `onclose`): a frame cut by the close is now named while the
  session reads closed, so `onError` → `lost()` resumes instead of failing the run; this is what the frames still
  pending already got from `failAll`. Consistent; the WebTransport session's reset path not examined.
* **`lastError`**: an error of a lost ask (`…; asked again`, not lossless) is dropped once its own frame has been shown
  after it; `errors` itself is kept whole (the lab and telemetry read it). It parses the text `controller.js` writes,
  as the lossless clause before it did.

**M1 (minor, one line): a switch during the dial is not counted.** The record is cleared in `adopt`, after the dial,
so a change or an `offline` that comes while the next session is being dialled (the page's first dial, or a re-dial)
is erased, and that session's silence moves the page to the WebSocket — the release's behaviour, so no regression.
Smallest change: clear it in `resume()` where the old session is dropped, not in `adopt` (`dial-window.diff`, the
same line moved). With it, both during-dial probes give quic, quic, tcp, and the whole `downloader.test.mjs` passes,
the fix's own tests included; a recycle then carries the record to the session it swaps in (off by default). Appended
as WIFI-SWITCH-DURING-DIAL-FIX and its review, after the rerun, so the counted run is not voided.

## (2) A better design or a patch?

The fix is about 8 lines in `downloader.js` (a flag and its two-line doc, one line in `networkChanged`, one in `adopt`,
`offline`'s listener from 1 line to 4, the condition), 1 in `ws-session.ts` (+4 in `frame-session.ts`), 4 in the viewer.
For the same behaviour I find nothing materially shorter: the flag cannot be derived from `linkType` (Safari's
`offline`/`online` leaves it unchanged), and the viewer needs the per-frame record because `errors` is read elsewhere.

**D1, the simpler design (the owner's):** drop the network events from the rule. "A silent session re-dials
WebTransport the first time in a page; a second silence moves the page to the WebSocket": one counter in `lost()`,
about 2 lines instead of 8, no `offline` listener change, no `navigator.connection` reading, and the same on Safari as
on Android (Safari's handover with no event is then kept on WebTransport too, which the fix cannot do). Not the same
behaviour: macOS 15 Safari's stall moves after a second stall (about 6 s more once a page, **derived**), and a second
switch in one page moves the page to the WebSocket. Not worth holding the release fix for: it needs its own emulator and
Safari runs. The owner's choice.

## Plain words for the owner

The fix's code does what it says and every new test catches the break it was written for. One gap: if the phone
changes network while the viewer is reconnecting, the change is forgotten and the page drops to the slower connection,
as it did before the fix; a one-line move closes it, queued after the running check. A simpler rule — retry the fast
connection once, then fall back — would remove the network listening altogether but costs Safari one extra stall;
that is your call.
