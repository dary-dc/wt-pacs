# After a short drop that ends the session, how soon does the viewer paint again?

*2026-12-23. Follows [`short-drops.md`](short-drops.md) §3, which found that Chrome and Safari end WebTransport at the
first send into a removed address and left the reader's wait to the product's re-dial, not measured. This page
pre-registers its run 2026-12-23, before the first counted run, by the session that runs it (the queue's rule: the
page pushed first, its commit cited in the result). Labels: **measured** (a row saw it, the rows named), **derived** (a
step written out from code or rows), **theory** (follows from the code, not checked).*

## 1. The decision

Does the downloader's re-dial need a change for short drops?

* **(a)** In every round of a cut, the frame the reader is on when the path returns is painted within about `redialMs`
  of the return — pre-registered as **at most 1.5 s after the restore** (`redialMs` 1 s, plus 0.5 s for a loopback dial
  and one paint, which the control bounds) — and no frame stays failed: nothing to do.
* **(b)** Later than that in any round, or the frame not painted within 60 s of the restore: the re-dial's schedule is
  the fix, and its row is appended with the rounds that showed it.

## 2. What the code predicts (*theory*, from `client/transport/downloader.js` and `client/view/controller.js` at `54c595106`)

The path, on the product's page with the `on-demand` preset (every step asks its frame of the wire):

1. The reader's first step after the cut asks; on Chrome and Safari that send ends the session (short-drops §2,
   *measured*: 0.03–0.32 s). The ask rejects, `lost()` sees the session closed and `resume()` starts.
2. `resume()` dials up to `tries: 5` times, `redialMs: 1000` apart. A dial that times out doubles `dialMs` (5 s, then
   10 s, 20 s, up to 120 s). Commands that arrive meanwhile wait on the resume (`live()` awaits `resuming`).
3. Five failed dials fail every wanted and owed frame `lost`; the view shows the failure and wants the frame again after
   `RETRY_MS` (1 s), which dials again; so a reader who waits is served by whichever dial follows the restore.

What a dial into the removed address does is not in the code: it may **fail at once** (no route, a send error) or
**hang** (sent where no one answers, until `dialMs`). The predictions split on it:

| cut | dials fail at once | dials hang |
| --- | --- | --- |
| `removed-3s` | the try after the restore serves: painted R+0.0–1.5 s, (a) | the first dial (from ~0.2 s, 5 s budget) is in flight at the restore: painted when its handshake's retransmission gets through, R+0–2.2 s, else after its timeout, the 1 s wait and a new dial, about R+3.5 s, (b) |
| `removed-20s` | five tries spent by ~5 s: the frame shown failed ("asked again"), re-wanted every ~1 s; painted R+0–2.5 s | two dials time out (5 s, 10 s) by ~17 s, no `lost`; the third (20 s budget) is in flight at the restore: painted when its handshake gets through, anywhere in R+0–17 s |

The server writes the owed frame's ask (`ask written`, its debug line) only once a session after the restore carries
it: its time, against the paint's, splits the wait into the re-dial and the paint.

* **P1** (`none`): every step painted; each step's paint is the control's wait.
* **P2** (`removed-3s`, Chrome and Safari): the session ends at the first step; the owed frame is painted after the
  restore in every round.
* **P3** (`removed-20s`, Chrome and Safari): the owed frame is painted after the restore in every round, never left
  failed.
* **Refutes**: a session that survives the cut refutes P2's first clause for that browser (the round is then a ride, not
  a re-dial, and is reported so); a frame not painted within 60 s of the restore refutes P3.

The decision reads the owed frame's paint against §1's 1.5 s; the split above says only which mechanism a time points to.

## 3. Protocol

**The page** is the product's viewer as the dev host serves it, `http://127.0.0.1:<port>/?preset=on-demand`, no lab
parameter, the TypeScript WebTransport client, its server `series-server` on `https://10.77.0.1:4433/` (a loopback alias),
the certificate trusted by the System keychain as in short-drops. Chrome's dev host (port 8765) names the leaf's hash in
its transport file (`cert_sha256`, as the product's dev host does); Safari's (8766) does not, as short-drops. **The series**: 80 frames, each the contract's 16-bit
grey HTJ2K codestream (`client/contract/frames/grey-16.j2c`, 38 KiB) with its xxh3 digest.

**A round**, by the browser's WebDriver (`lab/redial-after-drop/drive.py`): a new browser session opens the page and
waits for frame 1's paint; the page's own status line is then watched (each change of `#number` and `#status`, with the
host's clock). The cut removes the alias; from then a step (an `ArrowRight` key event) every 500 ms until the alias is
restored, `gone` seconds later; then no step. The owed frame is the one on screen at the restore. A round ends when it is
painted (`#number` reads `k / 80` without `· …`) or 60 s after the restore. Painted = the first change after the
restore that shows it.

**Cells**: Chrome and Safari × `none` (3 s of steps, no cut), `removed-3s`, `removed-20s`; three rounds a cell, 18
rounds, one seeded order (seed 1223) across both browsers, each round a fresh browser session. One `macos-26` runner
(`.github/workflows/redial-after-drop.yml`), behaviour only.

**Reads**: the owed frame's paint from the restore, any frame shown failed and when (the status line's `error:`), each
step's paint before the restore, and the owed ask's `ask written` on the server's clock (the same host's).

### Setup (not counted; one round a cell)

* Run 51269629676 at `4e473e118`: Chrome refused the keychain's leaf from the viewer (server: `certificate unknown`, 3 of
  3), unlike short-drops' page; Chrome's page now pins it by hash. The server logs a session only at its end, and
  Safari's outlived their rounds, so the per-round session count is replaced by the owed ask's `ask written`.
* Run 51271657487 at `e3e8d880d`, the rig as counted: every cell read. Seen, not counted: Safari's control stepped
  frames 3–8 with none painted; the server wrote their asks 13 s later, on a new session, and the page reported the
  WebGL2 context lost at 15 s (2 of 2 setup runs). The counted control cell reads it three times.

## Fixtures and limits

One GitHub-hosted macOS runner, loopback, both ends on one host; the address removed from an interface that stays up, as
short-drops' `removed-*`; the browsers its image ships; an 80-frame series of one small codestream; the `on-demand`
preset alone (a preset that holds frames nearby would paint the steps it holds without the wire). Not a real radio, not a
phone, not iOS or Android. Behaviour, and times only against the control on the same runner: no time here is a phone's.
