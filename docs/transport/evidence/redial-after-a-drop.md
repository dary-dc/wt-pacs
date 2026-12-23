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
  frames 3–8 with none painted; the server wrote their asks 13 s later, on the round's first session, and the page reported the
  WebGL2 context lost at 15 s (2 of 2 setup runs). (*Corrected 2026-12-23*: this said "on a new session". *Derived* from
  setup 2's `server.log`: the session whose reads match the round's six asks and its fill, `fill_misses=1 tile_misses=6`,
  ended at 07:07:29; a second, `fill_misses=1 tile_misses=0`, ended at R+16.38 s, after the context was lost.) The counted control cell reads it three times.

### Counted

Run 51273372010 at `d4ad37cc7` (this page's predictions unchanged since `b4296c847`; §3 as of `ddaf7fde0`), 2026-12-23
07:11–07:23 UTC, one `macos-26` runner (macOS 26.7.3, arm64), Chrome 159.0.8154.59 and Safari 27.2, 18 rounds; one void
(order 0, Safari `removed-3s`: its WebDriver session was gone at the round's end). Rows:
[`lab/redial-after-drop/rows/counted/`](../../../lab/redial-after-drop/rows/counted/) (`rows.jsonl`, `server.log`,
`where.txt`), read by [`summary.py`](../../../lab/redial-after-drop/summary.py) into `summary.txt`.

### Results (*measured*, behaviour; times from the restore, R, on the host's one clock)

| cut | Chrome: owed frame painted | Safari: owed frame painted |
| --- | --- | --- |
| `none` (control) | R−0.05 to R+0.03 s, 3 of 3; 6–7 of 7 steps painted | **not painted in 60 s**, 3 of 3: only the first step painted; the server wrote the next asks at R+12.9–13.0 s on the same session, and the page showed "the WebGL2 context was lost" at 15.4–15.5 s from the first step |
| `removed-3s` | **R+2.06 s**, 3 of 3 (ask written R+2.04–2.05) | **R+2.93 s**, 2 of 2 (ask written R+2.92) |
| `removed-20s` | R+0.35–0.76 s, 3 of 3 | **R+17.98–19.07 s**, 3 of 3 (ask written R+17.96–18.09) |

No frame was shown failed in any cut round (0 `error:`), so no five-try give-up happened in 20 s, either browser. In
every cut round, 11 of 11, the server wrote frames 1–4 (the first four steps after the cut, which the reader had left)
before the owed one, on the session after the restore.

Every handshake the server logged as ended after the restore in a `removed-3s` round (the server logs a connection at its
end; the quoted text is the client's close as the server received it):

| round | ended | the server's line | serving session's first ask |
| --- | --- | --- | --- |
| 6, Chrome | R+0.89 s | `handshake: aborted by peer: … No recent network activity after 4008798us. Timeout:4s` | R+2.03 s |
| 7, Chrome | R+0.95 s | the same, `after 4082705us. Timeout:4s` | R+2.01 s |
| 13, Chrome | R+0.16 s | `incoming session: connection aborted by peer: the cryptographic handshake failed: error 46: TLS alert error` | R+2.03 s |
| 13, Chrome | R+0.94 s | the same as 6, `after 4092326us. Timeout:4s` | |
| 16, Safari | R+0.17 s | the same as 13's `error 46` | R+2.90 s |
| 8, Safari | none | | R+2.89 s |

Each `Timeout:4s` close less its idle time puts that dial's start at R−3.12 to R−3.15 s, 0.01–0.02 s after the cut's first
step (*derived*). Order 6 also logged one at R+8.34 s, a dial started R+4.25 s, after the paint; out of this read. TLS
alert 46 is `certificate_unknown` (RFC 8446 §6.2), sent by the client.

### Verdict, with its scope

* **P1 held for Chrome, refuted for Safari**: Safari's viewer, stepped every 500 ms on demand with no cut, painted one
  step and then nothing for 60 s, 3 of 3 (and 2 of 2 in setup). Safari's cut cells are therefore not read as the re-dial's
  alone. *Theory*, not tested: the asks sat in Safari's session about 13 s, and the lost WebGL2 context is either the
  runner's paravirtual GPU or the page's; which one is the next row's to say.
* **P2 held** (painted after the restore, every round), and **P3 held** (never left failed).
* **The decision: (b).** Against §1's 1.5 s, Chrome's `removed-3s` (2.06 s, 3 of 3) and both Safari cut cells are later;
  Chrome's `removed-20s` is within it. *Corrected 2026-12-23* (this said Chrome's 2 s was a dial in flight at the
  restore "its handshake through about 2 s later"): the dial made at the cut never got through. *Derived* from the table
  above and `resume()`: Chrome ended it itself at R+0.89–0.95 s, 3 of 3, after 4 s with nothing received (its close says
  `Timeout:4s`, before the downloader's 5 s `dialMs`); the downloader slept `redialMs` (1 s) and dialed again, and that
  dial served at R+2.0 s. The `error 46` handshakes (order 13 Chrome, order 16 Safari, R+0.16–0.17 s) are refused by the
  client, why not determinable here. What decides both: the client's own trace of each dial (its start, end and error
  name), which these rows lack. The re-dial's schedule is the fix; so is the re-ask, which puts four left frames on the wire ahead of the one on screen, 11 of 11.
* **Scope**: one GitHub-hosted macOS runner, loopback, an address removed from an interface that stays up; two
  releases; three rounds a cell; one small codestream, 38 KiB a frame, so the four stale frames cost little here and more
  on a phone's link (*derived*, not measured). Behaviour only: no time here is a phone's.

## 4. The fix: each dial traced, then the re-dial's wait (2026-12-23)

### What a dial across the cut does (*measured*, Chrome; setup, not counted)

Run 51279694064 at `a20adafe1`: Chrome 159.0.8154.59 alone, the rig of §3 with Chrome's own net-log per round
(`--log-net-log`), 2 rounds a cell, seed 1224. Each WebTransport dial read by
[`netlog.py`](../../../lab/redial-after-drop/netlog.py): [`rows/setup-trace/dials.txt`](../../../lab/redial-after-drop/rows/setup-trace/dials.txt).
In all four cut rounds, the same sequence:

1. The step after the cut ends the session: `Write failed with error: -108` (Chrome's `ADDRESS_INVALID`).
2. The downloader dials again within 0.01 s. That dial's Initial is "sent" with no write error and resent on QUIC's
   backed-off timer, at +0, +0.4, +1.1 and +2.4 s; nothing answers. Chrome ends it itself at +4.06 to +4.15 s:
   `No recent network activity after 4119659us. Timeout:4s` (QUIC error 25), before the downloader's 5 s `dialMs`.
3. A dial in flight at the restore sends nothing between its last resend and that end: in both `removed-3s` rounds it
   ended at R+0.94 and R+1.09 s with no packet after R−0.66 s, so the path's return went unseen.
4. The downloader then sleeps `redialMs` and dials again: started R+2.01 and R+2.25 s (1.06 and 1.16 s after the end;
   the rest is the transport file's read), answered in 3 ms, painted R+2.05 and R+2.30 s. On `removed-20s` the same
   cycle repeats every 5.2 to 5.4 s, five dials in all, the fifth (the last the budget allows) serving at R+1.0 and R+1.3 s.

No `error 46` was seen (0 of 2 `removed-3s` rounds against 1 of 3 Chrome rounds in §3's counted run): why the client
refused that crossing handshake stays undetermined, and the counted run below keeps the net-log to catch it. A second setup
run, 51282136975 at `ec39a0f00` (the same rig and page, the net-log trimmed on the runner), shows the same sequence in its
four cut rounds: [`rows/setup-trace-2/dials.txt`](../../../lab/redial-after-drop/rows/setup-trace-2/dials.txt).

### The options, simplest first

* **(1) Re-ask only what is still wanted, the frame on screen first.** Ruled out as the cause: the owed ask was written
  0.01 s after the first ask on the new session in both `removed-3s` rounds (0.03–0.15 s after 40 left frames on
  `removed-20s`), against a 1.1 s wait before the dial. Its cost grows with the frames left and the link (*derived*); it
  is a question of its own (a group's keyframe must still go first), not this fix.
* **(2) A fresh dial every `redialMs` while one is pending.** Ruled out by the browser's budget: each failed handshake
  counts against a page for five minutes and delays its next dial ([`../../ARCHITECTURE.md`](../../ARCHITECTURE.md)
  §Re-dial and re-issue, Chromium's throttle): a dial a second through a 20 s loss is about 20 failed handshakes, and from
  the second each delays the next by 10·2^(n−1) ms, up to 60 s.
* **(A) Tries start `redialMs` apart, not `redialMs` after a failure.** A dial Chrome held for 4 s is followed at once.
  Chosen: it removes the 1 s step 4 adds, and leaves a dial refused at once as it was. Because a Chrome try then takes
  about 4.2 s, not 5.3 s, `tries` goes from 5 to 6, so the budget still covers what it covered (about 25 s against 26 s,
  *derived* from step 2's numbers); with 5, a 20 s loss would spend it just before the restore.

What (A) cannot remove is step 3: the dial in flight at the restore is dead to it until Chrome ends it.

### Predictions (*derived* from the trace and the change, before the counted run)

* **Q1** (`removed-3s`): the fix paints at about R+1.0 s (the crossing dial's end, R+0.9–1.1 s, then a 3 ms dial), within
  §1's 1.5 s, 3 of 3; the page before the fix at about R+2.0–2.3 s, as §3.
* **Q2** (`removed-20s`): no frame shown failed with either; the fix paints within R+0–4.3 s, the page before it within
  R+0–5.4 s; three rounds do not separate them.
* **Q3** (`none`): the two pages the same (no dial is made).
* **Refutes**: a fix round in `removed-3s` past 1.5 s, or any frame shown failed with the fix.

### Protocol (counted)

The rig of §3, Chrome only (Safari's cells wait on its stall with no cut, §3), two pages on the same host: **fix** (this
branch) and **current** (the same tree with `client/transport/downloader.js` from `e8a4fba8e`, run.sh's `CURRENT`). Cells
`none`, `removed-3s`, `removed-20s` × the two pages, three rounds each, 18 rounds in one seeded order (seed 1225), a fresh
browser a round, the net-log kept. Read as §3: the owed frame's paint from the restore, failures shown, the owed ask's
`ask written`; and each dial from the net-log. One `macos-26` runner.

### Counted results (*measured*, behaviour; times from the restore, R)

Run 51282772359 at `cb9df960c`, created 08:06:29 UTC, after this section's protocol and predictions were pushed at
`92a670547` (08:06:17 UTC); 2026-12-23 08:12–08:15 UTC, macOS 26.7.3 arm64, Chrome 159.0.8154.59, 18 rounds, none void.
Rows: [`rows/counted-fix/`](../../../lab/redial-after-drop/rows/counted-fix/) (`rows.jsonl`, `server.log`, the
trimmed net-logs, `summary.txt`, `dials.txt`).

| cut | fix: owed frame painted | current: owed frame painted |
| --- | --- | --- |
| `none` | R+0.01 to R+0.02 s, 3 of 3 | R+0.01 s, 3 of 3 |
| `removed-3s` | **R+1.04, 1.10, 1.14 s** | R+1.96, 2.14, 2.15 s |
| `removed-20s` | R+0.94, 1.14, 1.18 s | R+0.58, 0.68, 1.00 s |

No frame shown failed in any round, either page. From the net-log: after a dial Chrome ended for silence, the fix's next
dial started 0.02–0.11 s later in `removed-3s` and 0.07–0.33 s later in `removed-20s` (the gap grows with each failure:
the transport file's read and the browser's throttle), the current page's 1.05–1.30 s later. In `removed-20s` the fix
made six re-dials, the sixth serving, 3 of 3; the current page five, the fifth serving, 3 of 3. No `error 46` in any
round (0 of 6 `removed-3s` rounds here, 0 of 10 across this section's runs). The owed ask was written 0.01–0.02 s after
the first ask on the new session in every cut round.

### Verdict, with its scope

* **Q1 held**: with the fix, Chrome paints the reader's frame R+1.04–1.14 s after a 3 s loss, 3 of 3, within §1's 1.5 s;
  the page before it R+1.96–2.15 s, interleaved on the same runner. **Q2 held**: nothing shown failed; three rounds do not
  separate the pages on 20 s. **Q3 held**: the control is the same.
* **`tries` 6 is needed with the fix**: every fix round on `removed-20s` was served by its sixth re-dial, so with 5 it
  would have shown the frame failed, 3 of 3 (*derived* from the dial count).
* **What stays**: the dial in flight at the restore is dead until Chrome's own 4 s handshake timer ends it (step 3). The
  reader's wait is the rest of that dial: after the fix it is 0 to about 4.2 s by where the loss ends in a dial's cycle,
  before it 1 to about 5.3 s (*derived* from step 2's timings, not measured past these two loss lengths). The 3 s cell
  lands near 1 s by its length.
* **Not determined**: why the client refused a crossing handshake with `error 46` in §3 (not seen again in 10 rounds).
* **Scope**: one GitHub-hosted macOS runner, loopback, an address removed from an interface that stays up; Chrome 159
  alone; three rounds a cell; behaviour, and times only between the two pages on the same runner. Safari is not read.

## 5. The dial crossing the restore, over loss lengths (2026-12-23)

### The decision

§4 leaves the reader's wait to the dial in flight at the restore. Is it what a reader sees, and does it need a fix?
**(a)** every cell's owed frame painted within §1's 1.5 s: nothing to do, and this section says why §4's range was wrong;
**(b)** past 1.5 s where a prediction below puts it: the options, simplest first — **(1)** nothing, the reader's wait is
Chrome's own handshake timer, said in the design; **(2)** one more dial when the pending one has been silent past
`redialMs`, at most two in flight, ruled out if the browser's handshake throttle (`../../ARCHITECTURE.md` §Re-dial and
re-issue: from a host's second failure each new dial waits `10 * (1 << (pending - 1))` ms × 0.5–1.5) would hold a dial
past `redialMs` within §4's 20 s loss, or if the server's admission refuses two handshakes from one page; **(3)** on a
device, the network-change event the lab's `networkChange` options act on, ruled out here (a loopback alias raises no
such event; it is a phone row's).

### Predictions (*derived* from §4's traces, before the counted run)

From §4's net-logs: a dial made while the address is gone sends its Initial at +0 and resends at about +0.4, +1.0 and
+2.3 s; Chrome ends it at +4.0–4.15 s; the fix's next dial starts 0.02–0.33 s later. Two readings of a resend made after
the restore R:

* **H-heard**: it reaches the server and is answered, so the paint follows the crossing dial's next resend. Waits:
  1.0 s loss about 0.05 or 1.35 s (on the edge of the +1.0 resend), 1.5 s about 0.85, 2.0 s about 0.35, **2.5 s
  1.6–1.9**, 3.0 s 1.1–1.4, 3.5 s 0.6–0.9, 4.0 s 0.1–0.4, 4.5 s 0.05–0.4 (the second dial's +0.4 resend), 5.0 s 0.15–0.5.
* **H-dead** (§4's reading): nothing in flight at R is answered; the paint follows the dial's end. Waits: **1.0 s
  3.1–3.4**, **1.5 s 2.6–2.9**, **2.0 s 2.1–2.4**, **2.5 s 1.6–1.9**, 3.0 s 1.1–1.4, 3.5 s 0.6–0.9, 4.0 s 0.1–0.4,
  **4.5 s 3.8–4.3**, **5.0 s 3.3–3.8**.

The 1.5, 2.0, 4.5 and 5.0 s cells separate them: H-heard is refuted by any of them past 1.5 s with no answer to a resend
after R (`crossing.py`'s `answered`), H-dead by any answer to one. Either way **(b)** is expected at 2.5 s; **(a)** refutes
both. The re-ask of the frames left, 0.01–0.02 s after the first ask on the new session in §4, is predicted the same.

On (2), *derived* before the run: a dial silent past `redialMs` is every dial in its tail (+2.3 s to its end), so (2)
adds one dial per 4.1 s cycle, and a 20 s loss fails about ten handshakes, not five. The throttle's hold on the tenth is
10 · 2⁹ ms × 0.5–1.5 = 2.6–7.7 s, past `redialMs` from about the seventh (0.64–1.9 s); so (2) is predicted ruled out,
and is chosen only if the run shows it is not.

### Protocol (counted)

The rig of §4, Chrome only, this branch's page alone (the fix of §4). Cells `none` and `removed-1.0s` to `removed-5.0s`
in 0.5 s steps; the loss is now timed from the cut (`drive.py`'s `gone_s`; §3 and §4 timed it from after the first step,
3.08–3.23 s for 3 s). Two rounds a cell, 20 rounds in one seeded order (seed 1226), a fresh browser a round, the net-log
kept. Read per round: the owed frame's paint from R (`summary.py`) against the age at R of the dial in flight, its
packets after R and whether one was answered ([`crossing.py`](../../../lab/redial-after-drop/crossing.py)); each dial
(`netlog.py`). One `macos-26` runner; rows into `rows/crossing/`.

### Counted results (*measured*, behaviour; times from the restore, R)

Run 51289803223 at `599bfb563`, created 08:44:55 UTC, after this section's protocol and predictions were pushed at
`96d5ff920` (08:44:39 UTC); rounds 2026-12-23 08:47–08:50 UTC, macOS 26.7.3 arm64, Chrome 159.0.8154.59, 20 rounds,
none void. Rows: [`rows/crossing/`](../../../lab/redial-after-drop/rows/crossing/) (`rows.jsonl`, `server.log`, the
trimmed net-logs, `summary.txt`, `crossing.txt`, `dials.txt`). The loss as timed (R − cut) ran 0.04–0.25 s past its cell's
name.

| loss (s) | owed frame painted | the dial in flight at R: age, ended |
| --- | --- | --- |
| 1.08, 1.10 | R+3.05, 3.07 s | 1.05, 1.07 s; R+3.01, 2.99 s |
| 1.56, 1.61 | R+2.56, 2.54 s | 1.52, 1.58 s; R+2.52, 2.48 s |
| 2.05, 2.13 | R+2.13, 2.06 s | 1.97, 2.10 s; R+2.07, 2.01 s |
| 2.63, 2.67 | R+1.48, 1.56 s | 2.60, 2.62 s; R+1.41, 1.49 s |
| 3.04, 3.11 | R+1.03, 1.18 s | 3.01, 3.06 s; R+0.99, 1.07 s |
| 3.59, 3.61 | R+0.54, 0.57 s | 3.56, 3.56 s; R+0.50, 0.52 s |
| 4.18, 4.25 | R+4.22, 4.12 s | 0.02, 0.03 s (the second dial); R+4.07, 4.02 s |
| 4.54, 4.59 | R+3.98, 3.68 s | 0.30, 0.44 s (the second); R+3.82, 3.63 s |
| 5.02, 5.15 | R+3.26, 3.16 s | 0.88, 1.03 s (the second); R+3.19, 3.01 s |
| `none` | R+0.01, 0.01 s | none |

In every cut round a dial was in flight at R and none of its packets was answered: it resent after R in 9 of 18 rounds
(up to three resends, R+0.11 to R+2.46 s) and heard nothing, then Chrome ended it for silence at 4.0–4.1 s of age. The
next dial was answered at once and the frame painted 0.04–0.16 s after the crossing dial's end. The server did receive
from each crossing dial: each of the 18 logged one `session ended err=handshake: aborted by peer` (11) or `err=incoming
session: connection aborted by peer` (7), carrying Chrome's "No recent network activity … Timeout:4s", at that dial's
end. So after the restore the dial's packets reach the server and the server's do not reach the dial; why is not
determined (its local address is not in its net-log). No frame shown failed; the owed ask was written 0.00–0.04 s after
the first ask on the new session in every round.

### Verdict, with its scope

* **H-dead held, H-heard refuted** in each separating cell (1.5, 2.0, 4.5, 5.0 s past 1.5 s, no resend answered). By the
  dial's age at R, the reader's wait is that dial's remaining life plus 0.04–0.16 s: R+0.54 to R+4.22 s here, past §1's
  1.5 s in 13 of 18 cut rounds. The 4.0 s cell, predicted 0.1–0.4 s by its name, ran 4.18–4.25 s and so fell just after
  the second dial's start (age 0.02–0.03 s): the prediction by the age held there too. Over a loss ending at a uniformly
  random point of the dial's 4.1–4.2 s cycle, the wait is past 1.5 s about two times in three and 2.1–2.2 s on average (*derived* from these rows' ages and ends).
* **Outcome (b): option (1) chosen, nothing in code.** (2) is ruled out as predicted: by the throttle's rule a second
  dial per cycle fails about ten handshakes over a 20 s loss, and from the eighth failure the next dial is held
  0.64–1.9 s (corrected from the prediction's "seventh"; the numbers stand), for five minutes, so a second drop starts
  throttled; it would trade this wait for longer ones after long losses (*derived*, not run). (3) cannot be read on a
  loopback alias. The wait is Chrome's own 4 s handshake timer on a dial whose answers do not reach it; `design.md` says so.
* **The re-ask of the frames left** costs 0.00–0.04 s: nothing to do.
* **Scope**: one GitHub-hosted macOS runner, loopback, the address removed from an interface that stays up (a stand-in
  for a loss: whether a real link's return reaches a crossing dial is a phone's question); Chrome 159 alone; two rounds a
  cell; behaviour and its order on Chrome's and the server's clocks, no time here a phone's.

## For the owner, in plain words

We cut the network under the real viewer for 3 s and for 20 s while a reader kept stepping, and timed how long after the
network came back the picture the reader was on appeared. Chrome took 2 s after a 3 s cut and under 1 s after a 20 s
one; we had said anything over 1.5 s means the reconnect needs work, so it does. Two things to fix: the reconnect keeps the connection
attempt it made while the network was gone, which Chrome itself gives up on about 1 s after the network is back, and only
then waits 1 s and tries again (corrected 2026-12-23: we first wrote that this attempt finished about 2 s late), and when it
reconnects it first re-fetches the four pictures the reader stepped past before the one on screen. Safari took 3 s and
18–19 s, but Safari's viewer also stalled with no cut at all — one step painted, then nothing for a minute — so Safari
first needs its own look: either a real Safari bug in our viewer or the test machine's graphics. Both fixes are queued.

*The fix (2026-12-23, §4).* We recorded Chrome's own log of every connection attempt. The attempt made while the network
is gone keeps quiet for its last second or two and Chrome only gives up on it 4 s after it started, so it never notices
the network came back; our code then waited a further second. Now the next attempt starts at once when the previous one
took more than that second. After a 3 s cut the picture now comes back in about 1.1 s instead of 2.1 s, with nothing
else changed. It still depends on luck: an attempt started just before the network returns can still keep the reader
waiting up to about 4 s, which is Chrome's timer, not ours; the next row measures it over many cut lengths. Re-fetching
the skipped pictures first cost 0.02 s here and is left as it is.

*The dial crossing the restore (2026-12-23, §5).* We cut the network for every length from 1 s to 5 s in half-second
steps. When the network comes back, Chrome's connection attempt in progress never hears the server, though the server
hears it, and Chrome gives up on it 4 s after it began; only the next attempt works. So the picture comes back anywhere
from half a second to just over 4 s later, depending on when in that 4 s the network returns: past the 1.5 s we aim for
in 13 of 18 tries. Starting a second attempt alongside would make Chrome slow down every attempt after long cuts, so we
leave it: the wait is Chrome's own timer, and the design now says so. Whether a real Wi-Fi or mobile network behaves like
this test is for a phone to show.

## Fixtures and limits

One GitHub-hosted macOS runner, loopback, both ends on one host; the address removed from an interface that stays up, as
short-drops' `removed-*`; the browsers its image ships; an 80-frame series of one small codestream; the `on-demand`
preset alone (a preset that holds frames nearby would paint the steps it holds without the wire). Not a real radio, not a
phone, not iOS or Android. Behaviour, and times only against the control on the same runner: no time here is a phone's.

For a rerun on this rig (the review's minors, not read here): a round whose WebDriver cleanup fails loses its reads with it
(`one_round`'s `finally`), as order 0 did; and in 2 of 3 Safari `removed-20s` rounds the paint follows its ask by about
1 s (R+18.09→19.07, R+17.97→18.97 s) against at most 0.02 s elsewhere, unexplained.
