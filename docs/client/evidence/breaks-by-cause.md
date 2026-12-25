# Does the visit report name each drop's cause?

Pre-registered 2026-12-24 by the session that built the record (`breaks`, schema 5, schema 6 once merged with the report's `memory`,
[`adr/telemetry-in-production.md`](../../adr/telemetry-in-production.md) §8), before any counted run. Behaviour only: no time here
is a phone's.

## 1. The decision

Reconnect first or move first is weighed by how often each case happens, and `claude/switch-cases:docs/native/evidence/switch-cases.md`
§2 has seven cells "not known" and names the visit's own record as what would tell. The record is worth shipping only if, on the drops
we can make, it names the cause the page can know and times the reader's wait right.

* **(a) Each emulated drop gives the right cause**: the record ships as built, and its lines are what fill §2's cells.
* **(b) A drop with no break, a wrong cause, a frame owed read as not, or a wait that is not the reader's**: a fix row and its review
  before the record ships.

## 2. Protocol

**The rig** is `lab/redial-after-drop` as [`transport/evidence/redial-after-a-drop.md`](../../transport/evidence/redial-after-a-drop.md)
§3 and §4 run it (the product's viewer, on demand, its server on a loopback alias; the cut removes the alias, a step every 500 ms until it is
restored), with one read added: at each round's end, after the owed frame's paint or 60 s, `drive.py` presses the page's own *report ⤓* and
catches the report before the download (`REPORT`), keeping its `openMs`, `breaks` and `breaksLeftOut` and the host's time of the press.
A break's time on the host's clock is that press's less `openMs` plus the break's own ms (*derived*; the report is made after one poll of
the view worker, so the error is that poll's few ms).

**Cells**: Chrome and Safari × `none`, `removed-3s`, `removed-20s`; three rounds a cell, seed 1224, one `macos-26` runner
(`.github/workflows/breaks-across-drops.yml`, a push to `claude/visit-records-switches` only). Read by
[`breaks_summary.py`](../../../lab/redial-after-drop/breaks_summary.py).

**Right**, per round, fixed here before the run:

1. A cut round holds at least one break of cause `closed` with no code, or `silent` (an address removed is a path gone, which the page can
   only see so; no code reaches the page over WebTransport, `docs/WIRE.md` §Refusing a series), its time after the cut and before the
   owed frame's paint; no `offline`, `online`, `type` or `back` (nothing the page could hear changed).
2. That break's `owed` is `true` (a step was waiting for its picture), and its wait is the next paint after it on the host's clock (the
   status line's first change to a frame without its waiting mark, the rig's own reading) less the break's time, within 0.25 s.
3. A `none` round holds no `closed` and no `offline`, `online`, `type` or `back`.

## 3. Predictions (*theory*, from the code at this branch and §4's trace of each dial)

* **Chrome, cut**: the step after the cut fails its write (`ADDRESS_INVALID`), the session closes, so one `closed`, `null`, owed,
  within 0.6 s of the cut; the re-dials that fail open no session, so no second break; its wait about the restore's distance plus 2 s
  (`removed-3s`: about 5 s; `removed-20s`: about 21 s).
* **Safari, cut**: one break, `closed` or `silent`; which is not predicted (Safari's dials across the cut are not traced).
* **Chrome, `none`**: no break.
* **Safari, `none`**: no break, or one `silent`: its asks sat about 16 s in the page's workers (`where-safari-holds-the-asks.md` §6); if
  the downloader held them owed with no byte, its stall drops the session and the record says so truly. Either is right by rule 3.

**Refuted by**: any round against §2's rules.

## 4. Results (*measured*, behaviour; times from the cut on the host's one clock)

Run 51493446330 at `9051a7608` (this page pushed at `4c741bf43`, before it; one setup run before it, 51492945313 at `214339c45`, never
reached a round: the server's macOS build failed on `TCP_USER_TIMEOUT`, Linux-only since `399b46138`, now swapped in
`lab/safari-session/macos_build.py` as the store's two calls are). 2026-12-24, one `macos-26` runner (macOS 26.7.3, arm64), Chrome
159.0.8154.59 and Safari 27.2, 18 rounds, none void. Rows: [`rows/breaks/`](../../../lab/redial-after-drop/rows/breaks/) (`rows.jsonl`,
`server.log`, `where.txt`), read into `breaks.txt`.

| cell | breaks, each round | the break's time | its wait against the rig's paint |
| --- | --- | --- | --- |
| Chrome `removed-3s` | one `closed`, no code, owed, 3 of 3 | +0.04 to +0.11 s | 4 064–4 215 ms; paint 4.10–4.32 s |
| Chrome `removed-20s` | the same, 3 of 3 | +0.05 to +0.08 s | 22 599–22 769 ms; paint 22.65–22.83 s |
| Safari `removed-3s` | the same, 3 of 3 | +0.05 to +0.10 s | 5 059–5 079 ms; paint 5.11–5.16 s |
| Safari `removed-20s` | the same, 3 of 3 | +0.04 to +0.26 s | 20 295–20 342 ms; paint 20.34–20.58 s |
| Chrome `none` | none, 3 of 3 | | |
| Safari `none` | none, 3 of 3 (the owed frame painted at 16.1 s, the held asks of §3) | | |

Each owed break's wait is 0 to 24 ms over the rig's own reading of the next paint, 12 of 12 (*derived* from `rows.jsonl`; the rig reads the
status line's change, the page its paint). No `offline`, `online`, `type` or `back` in any round; no second break in any cut round.

## 5. Verdict, with its scope

**(a)**: each emulated drop gave the right cause, 18 of 18, against rules fixed before the run. Chrome's prediction held as written (one
`closed`, within 0.6 s, its wait the reader's); Safari's, left open between `closed` and `silent`, read `closed`, 6 of 6; Safari's control
read no break, so its held asks never reached the downloader as owed. **Scope**: one macOS runner, loopback, an address removed from an
interface that stays up; two releases; three rounds a cell; a step every 500 ms; WebTransport only.

## 6. The other causes, beside the protocol (*measured*, behaviour; not counted)

[`lab/visit-report/breaks.mjs`](../../../lab/visit-report/breaks.mjs) on this container (Linux x86-64, headless Chromium 159.0.8154.112,
`series-server` and `dev-server.py` on 127.0.0.1, the same 80-frame series), one run each: rows
[`rows/breaks/2026-12-24.txt`](../../../lab/visit-report/rows/breaks/2026-12-24.txt).

| what was done | the break |
| --- | --- |
| the server stopped 6 s (`SIGSTOP`) while the reader stepped | `silent` 3.0 s after the stop, owed, its wait 3 076 ms: the paint came at the server's return |
| emulated offline 1.5 s, then online | `offline`, `online`, not owed; the session lived through it |
| hidden 1.2 s, then visible | `back` 1 201 ms, not owed |
| the server restarted (`SIGTERM`, started again) while idle, then a step | `closed`, no code, at the step that found it closed, owed, its wait 10 ms |
| the same over the WebSocket | `closed` 1006: the server's close, like a dropped socket's, reaches the page as 1006 |
| the same after a `silent` | `closed` 1006: a `silent` moves the page to the WebSocket (`lost()` in `client/transport/downloader.js`; [`websocket-fallback.md`](../../transport/evidence/websocket-fallback.md)), so a later close carries its codes |

Mutants of the page's wiring, each killed by the restart's run: no paint closing a wait (wait `null`), `owed` always false, the view
worker's end ignored (no break). Not exercised by any browser here: `type`, which only Chromium on Android reports.

## 7. A pair's two sessions (2026-12-24, the fix of the record; behaviour only)

*Question.* An optimal-quality series runs two sessions, the view's and its exact series' (`connectExact` in
`client/view/view-worker.js`); one drop ends both. Is one drop one break? §4 and §6 served a one-session HTJ2K series, so they could not
tell. *Theory, from the code:* before this fix each session posted its end, so a drop the exact session also saw (an exact frame owed,
or its next ask) gave two breaks; now only the view's session reports its ends (ADR §8), so it gives one.

*Measured, on this container* ([`lab/visit-report/pair-drop.mjs`](../../../lab/visit-report/pair-drop.mjs), Linux x86-64, headless
Chromium 159.0.8154.112, both `series-server`s and `dev-server.py` on 127.0.0.1): the pair `lab/redial-after-drop/pair.py` makes (an
80-frame AV1 depth-cut view of synthetic grey, G 8, coded here by ffmpeg's libaom at CRF 24, `pair.py` at `8964d0f0e`; the macOS round's
by aomenc at the ingest's settings, Q 24, as no ffmpeg there carries libaom; its exact series the 80 grey frames of §2), lossless
pressed, both servers stopped 16 s (`SIGSTOP`) while the reader stepped and pressed lossless again. Arms interleaved fix, mutant,
mutant, fix, fix, mutant; the mutant restores the exact client's `onEnded`. Fix: one `silent` break, owed, 3 of 3. Mutant: two, the
second the exact session's 4.6 s later, 3 of 3. Rows: [`rows/breaks/2026-12-24-pair.txt`](../../../lab/visit-report/rows/breaks/2026-12-24-pair.txt).

*Pre-registered before its run, for the macOS round* (`breaks-pair-drop.yml`: `PAIR=1 run.sh --pair`, Chrome, `removed-3s`, one round,
lossless pressed before the cut and again 0.5 s before the restore): one `closed` without code or `silent` break between the cut and the
paint, owed, and no second; `breaks_summary.py` fails a pair's round with more than one. Behaviour only: no time from it is a reader's.

*Run 51515833505* (`a9403db2e`, macos-26 arm64, Chrome 159.0.8154.59), the view at G 8: **no break**, against the rule; the rig's, not
the record's. The first group's eight frames came in one, so the reader's seven steps through the cut asked nothing of the view's
session, and the exact session, which met the drop at the second press, is no longer recorded. The view's picture stayed on screen, so
no reader was owed one: the record holds as ADR §8 words it. The rig changed to G 1, so the steps ask through the cut as §2's do; rerun
below. Rows: [`run-51515833505/`](../../../lab/redial-after-drop/rows/breaks-pair/run-51515833505/).

*Run 51516668722* (`3133e2ae0`, the same runner image and Chrome), the view at G 1: **right**, one `closed`, no code, +0.11 s after
the cut, owed, its wait 4 182 ms against the rig's paint at 4.29 s; no second break. The exact series' server logged one ask, the first
press's, and its session lived to the run's end, so this round does not show the exact session meeting the drop: it shows a pair's drop
read as §4's are, and the one-against-two is the Linux run's above. Rows: [`run-51516668722/`](../../../lab/redial-after-drop/rows/breaks-pair/run-51516668722/).

*Verdict, with its scope.* One drop is one break on a pair: the mutant's second break, 3 of 3 on Linux headless Chromium with both
servers stopped, is gone with the fix, 3 of 3; on macOS Chrome across a removed address, one round, one break. A drop that only the
exact session meets (the view idle, the reader waiting on a lossless frame with the view's picture on screen) now leaves no break, as
ADR §8 says. One container, one runner, one round there; synthetic frames; loopback.

## Fixtures and limits

One GitHub-hosted macOS runner; loopback; an address removed from an interface that stays up, which is not a change of network; and one
Linux container for §6 and §7, one run a row (§7: three an arm); §7 also synthetic AV1 frames, not a study. No phone, no radio, no real change of network: `type` and a Wi-Fi-to-mobile switch are held by the
unit tests (`client/viewer/telemetry.test.mjs`, `client/transport/downloader.test.mjs`) alone. Behaviour only: no time here is a phone's.

## For the owner, in plain words

When a person who said *Send* opens a series, their report now also lists every moment the connection broke or changed: the server
closed it, it went silent, the browser said offline or online, the phone's network type changed, or the person came back to the tab, with
how long they were away. For each, it says whether they were waiting for a picture at that moment and how long that picture then took.
We cut the connection on purpose 12 times in Chrome and Safari and each report said so correctly, with the right wait; with no cut it
listed nothing. What a browser cannot tell is why a connection dies: a server restart, a dead Wi-Fi and a timeout all read "closed, no
code" over WebTransport. Counted over many real visits, these lines are what tells how often each case of switching happens, the thing
the reconnect-or-move choice is waiting on. The words people agreed to said "times, counts, how you moved through the slices and the
browser's kind"; this adds when the connection broke and its type (Wi-Fi or mobile). *Decided 2026-12-24, the owner:* everyone is asked
again under new words that name it; a *Send* under the old words sends nothing until answered, a *Don't send* stands
(`docs/adr/telemetry-in-production.md` §7).
