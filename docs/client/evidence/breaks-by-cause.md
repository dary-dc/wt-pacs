# Does the visit report name each drop's cause?

Pre-registered 2026-12-24 by the session that built the record (`breaks`, schema 5,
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

## Fixtures and limits

One GitHub-hosted macOS runner; loopback; an address removed from an interface that stays up, which is not a change of network: no
`offline`, `online` or `type` is exercised, nor a return from hidden, a server's restart or a WebSocket close with its code. Those are
held by the unit tests (`client/viewer/telemetry.test.mjs`, `client/transport/downloader.test.mjs`), not by a browser here.
