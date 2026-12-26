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
  alone. (*Corrected 2026-12-23*: this said, as theory, that the asks sat in Safari's session. *Measured*
  ([`where-safari-holds-the-asks.md`](../../client/evidence/where-safari-holds-the-asks.md) §6): they sat in the page's
  workers, held about 16 s after the second paint, on two runner images; whether the view worker or the downloader is
  held is not read; a real Apple GPU not tried.)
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

## 5. The wait after a refused dial ends at a network's arrival (2026-12-25)

**Found** (*measured*, behaviour, the emulator's): `frames-over-http3.md` §The phone cell in the app's web view, its fifth
dry run (`claude/webview-fetch-fill-cell` `0b8ddfa6e`, rows `frames-over-http3/2026-12-25-webview-dry-5/`): in 24 of 24
WebTransport tries the session closed 0.15–0.22 s after the drop, the re-dial at once failed with no network up, the page
saw cellular 0.26–0.35 s after the drop, and the next dial came 1.000–1.002 s after the failure: `handover.py trial`'s
`extra` at the first drop 1.12–1.14 s in every WebTransport arm, `built` as shipped included.

**The change.** After a refused first dial or re-dial, the wait of §4 (`redialMs` less the dial's age) also ends at a
connection `change` or `online` that reaches a network, the same test as `networkChanged()`'s for a moved network (a new
type, not `none`; every event where the browser reports no type). Tries are counted as before; no option. §4's rule is
kept: a refused dial waits out `redialMs` unless a network arrives, and a dial held past it is followed at once.
Ruled out: a second dial while one is in flight (the browser's handshake throttle).

**Checked** (`client/transport/downloader.test.mjs`, the fake transport, a stand-in `navigator.connection`): a dial
refused, a `change` to `none` 20 ms later, one to `cellular` 100 ms later; the next dial follows the `cellular` within
50 ms, for a first dial and a re-dial alike, with `redialMs` 2000. Four mutants fail it: the wake dropped, `none` counted
as a network, the first dial's bare sleep, the re-dial's bare sleep.

**Prediction for the dry run rerun** (*theory*, pushed before the run): with the change, the WebTransport arms' `extra`
at the first drop falls from 1.12–1.14 s to under 0.4 s (the page's cellular 0.26–0.35 s after the drop less the close
at 0.15–0.22 s, plus a dial), the second drop and the `fetch-fill` arm unchanged. Refuted if any WebTransport arm's
first-drop `extra` stays at or above 1.0 s in most rounds.

**The rerun** (*measured*, behaviour, the emulator's). Run 51734662226, 2026-12-25 05:49–06:38 UTC, on
`claude/redial-on-network-return-webview` `48921a6f4`: `claude/webview-fetch-fill-cell` `87936ec45` with the wake alone
cherry-picked (that branch's `resume()` waits a flat `redialMs`; the wake ends it the same way), its workflow copied
under a new name; created after this section's prediction was pushed at `2fcd8b7b5`. The cell as dry run 5 ran it:
Android 36 `google_apis` x86_64 emulator, the snapshot's WebView 162.0.8232.0 the provider, the app shell probe holding
the page, 8 rounds of 4 arms interleaved, none void. Rows:
[`frames-over-http3/2026-12-25-webview-redial-wake/`](frames-over-http3/2026-12-25-webview-redial-wake/).

| arm | `extra` at the drop, dry run 5 | with the wake | at the return, dry run 5 | with the wake |
| --- | --- | --- | --- | --- |
| `built` | 1121–1134 ms | **208–290 ms** | 17–42 ms | 22–30 ms |
| `built&change=redial` | 1058–1138 ms | **0–249 ms** | 3–62 ms | 6–407 ms |
| `built&change=recycle` | 1058–1130 ms | **188–253 ms** | 4–18 ms | 7–35 ms |
| `fetch-fill` | −1–5 ms | 0–5 ms | −1–14 ms | 0–23 ms |

Outcomes as before: every WebTransport arm `died` at both switches (`recycle` `recycled` at the return), the fill
`moved` 16 of 16, nothing failed. `trial`: the fill shorter in 7 of 8 paired rounds against the best WebTransport arm,
median difference −201 ms (dry run 5: 8 of 8, −1123 ms).

**Verdict, with its scope.** The prediction held: the wait added at the drop fell from about 1.1 s to 0.2–0.3 s in
every WebTransport arm, 8 of 8 rounds each; what is left is the close and the dial after the page sees cellular. One
return in `change=redial` (round 3) added 407 ms, against at most 62 ms in either run; not explained, one round. Scope:
one GitHub-hosted Linux runner's emulator, its networks switched by the harness, one WebView build; behaviour and order
only, no time here is a phone's.

## 6. The page dials at a change to a new network while its session is open (2026-12-25)

*Pre-registered 2026-12-25 before the first counted run, by the row that made the change. Labels as above.*

**Found** (*measured*, behaviour, the emulator's): `docs/app/evidence/native-gain-android.md` at `1f6ab321c`
(`claude/native-gain-android`) §Results, run 51806019245, the page as shipped in the app shell probe's web view: in 3 of
16 Wi-Fi losses the web view did not close the session; the page saw `change` to cellular 310–358 ms after the drop,
dialled nothing, and waited for its own 3 s silence (fills, closed at 3101 and 3129 ms) or the web view's close at 1059 ms
(the read). Its loss there: 216–3084 ms in a fill and 30–981 in a read, against 108–260 for every Rust arm.

**The change.** `networkChanged()` (`client/transport/downloader.js`) dials when the connection's type moves to a type
other than `none` (the test §5 and the lab's `redial` already used), for every page: an open session is closed and a new
one dialled at once, owed asks asked again, idle or not, as the lab's `networkChange: "redial"` did. Where the browser
reports no type (desktop Chromium) a `change` dials nothing, as shipped: it fires on a "change in effective downlink or rtt estimates"
(the Network Information draft, quoted in [`network-change.md`](network-change.md) §7) and would close a live session; it still ends a refused dial's wait (§5). Removed: the
`networkChange` option, its `"recycle"` arm with the `recycle()` it called (*corrected 2026-12-26*: was "the `recycle()` it called stays for `recycleAtBytes`"; that trigger was retired 2026-12-25, so nothing else called it) and the lab page's
`change=`. Test (`downloader.test.mjs`, `aChangeToANetworkDialsWhileTheSessionIsOpen`, fake transport): a session open
and silent, a `change` to cellular, the next dial within 50 ms and the owed ask landing on it; it fails on the dial
dropped and on a dial only once the session is closed; the desktop case fails on an unknown type counted as a network.

**Protocol.** That page's §2–§6 as written, the **page arm alone** (its `native_gain.py` at
`claude/native-gain-android` `1f6ab321c`, pinned, its `ARMS` set to the page's): eight rounds of the read and the fill in
`orders(8, 20261225)`'s order, the same emulator image, WebView snapshot, probe, server flags and series; the page,
client and server this branch's (`claude/release-v0` `f238db911` and this change; the counted run's were `851d5130c`).
Workflow `.github/workflows/page-dials-at-change.yml`; `ROUNDS: 1` the dry run (the tools' check, not counted), 8 counted.

**Measures**, per loss, from the page's own events: whether the first dial after the drop comes at or before the first
`change` to a type not `none` plus 100 ms (*on the dial*), or waits for the session's end (*kept*); `native_gain.py
read`'s `loss_read`, `loss_fill`, `back`, `jump`; re-dials a try.

**Predictions** (*theory*). (P1) 16 of 16 losses *on the dial*, 0 *kept*; refuted by one *kept* loss. (P2) No loss over
1 s in either cycle (the counted run: 3 of 16, 0.98–3.08 s); refuted by one. (P3) At Wi-Fi's return the page now dials
too (a `change` to Wi-Fi): two re-dials a read try instead of one, and `back` may grow past the counted −6–27 ms (§5's
rerun: `change=redial` 6–407 ms at the return); recorded as this change's cost, not a refutation. The comparison with the
counted rows is of behaviour (P1, re-dials); their times are another runner's and are quoted beside, never subtracted.

P1 is read by [`on_dial.py`](redial-after-a-drop/on_dial.py) from `tries.jsonl`; on the counted run's rows it gives 3
*kept* of 16 (rounds 0 and 1 of the fill, round 3 of the read), as that page found.

*The dry run* (run 51846442734 at `969e91bcf`, `ROUNDS: 1`, the tools' check, not counted; rows in
[`redial-after-a-drop/2026-12-25-page-dials-dry-1/`](redial-after-a-drop/2026-12-25-page-dials-dry-1/), the 16 MB
logcat and the emulator's log left in the artifact): two tries, none void, both *on the dial*; the read re-dialled twice, once at the return.
§6 unchanged.

**Results** (*measured*, behaviour; run 51847474797 at `5815f9051`, §6 as pushed at `969e91bcf`, `ROUNDS: 8`; rows in
[`redial-after-a-drop/2026-12-25-page-dials-counted-51847474797/`](redial-after-a-drop/2026-12-25-page-dials-counted-51847474797/),
`on_dial.jsonl` and `read.jsonl` read from them). 16 tries, none void, cellular down before every drop, every page
started on Wi-Fi; the fixtures are that page's §6 but for the client.

| | this run (the change) | the counted run (as shipped, another runner) |
| --- | --- | --- |
| losses *on the dial* / *kept* | 16 / 0 | 13 / 3 |
| the web view closed the session before the `change` | **16 of 16** (closed 182–352 ms, `change` 305–433) | 13 of 16 |
| loss, fill | 219–403 ms | 216–3084 |
| loss, read | 1–371 ms | 30–981 |
| jump | 13–309 ms | 13–429 |
| back | **18–229 ms**, over 100 in 5 of 8 | −6–27 |
| re-dials a read try | 2 (one at the return) in 8 of 8 | 1 in 8 of 8 |

**Verdict, with its scope.** P1 and P2 hold, but **not by the change**: in this run the web view closed the session
before the page saw cellular in all 16 losses, so the page re-dialled on the close as shipped and the new dial at a
`change` with the session open never acted at the loss. Whether a kept session (3 of 16 before) is now dialled at the
change rests on the unit test alone (behaviour, fake transport); why none was kept here is **not explained** (one run
each; the chance of 0 of 16 at a rate of 3 of 16 is about 4 %, *derived*). P3 holds: the page now dials at Wi-Fi's
return, and on this emulator, whose cellular never goes, that adds a gap of 115–229 ms in 5 of 8 reads where the page
as shipped kept riding cellular. On a phone with mobile data not kept, the session on cellular ends when the OS tears
cellular down after Wi-Fi returns, and the page as shipped dials then (*theory*, not run): the change moves that gap to
the moment the page sees Wi-Fi rather than adding one; which is the shorter wait is a phone's question. Scope: one
GitHub-hosted runner's Android 36 emulator, WebView 162, its NAT for both networks, 593 KiB random frames, no loss or
shaping; behaviour and order, no time here is a phone's.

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

*The wake (2026-12-25, §5).* When the phone loses Wi-Fi, the connection fails, our code tries again at once, finds no
network, and then waited a full second before the next try, even though the phone had moved to cellular a tenth of a
second later. Now a phone reporting a new network ends that wait, so the next try starts as soon as cellular is up. On
the Android emulator in the app's web view this cut the extra wait at a Wi-Fi loss from about 1.1 s to about 0.2 s in
all three WebTransport versions; the HTTP/3 fill still wins, by about 0.2 s instead of 1.1 s. Measured on an emulator,
not a phone: it shows the order of events, not a phone's times.

*The dial at a change (2026-12-25, §6).* Sometimes the app's web view kept a connection open after Wi-Fi went, and the
page sat waiting 1 to 3 s although it already knew mobile data was up. Now every page starts a new connection as soon as
the phone reports a different kind of network, without waiting for the old one to be declared dead; the lab-only switch
that did this on request is gone. A test shows it happening within 50 ms. On the emulator rerun the web view never kept
a dead connection this time (16 of 16 closed it promptly, against 13 of 16 before), so the run could not show the fix at
work, only that nothing got worse at the loss. It did show its price: when Wi-Fi comes back the page now moves to it at
once, and that cost 0.1–0.2 s of extra gap in 5 of 8 reads on an emulator that never turns mobile data off. On your
phone mobile data goes away after Wi-Fi returns and the old page would have to reconnect then anyway (theory); whether
moving early or late is better is for a phone run.

## Fixtures and limits

One GitHub-hosted macOS runner, loopback, both ends on one host; the address removed from an interface that stays up, as
short-drops' `removed-*`; the browsers its image ships; an 80-frame series of one small codestream; the `on-demand`
preset alone (a preset that holds frames nearby would paint the steps it holds without the wire). Not a real radio, not a
phone, not iOS or Android. Behaviour, and times only against the control on the same runner: no time here is a phone's.

For a rerun on this rig (the review's minors, not read here): a round whose WebDriver cleanup fails loses its reads with it
(`one_round`'s `finally`), as order 0 did; and in 2 of 3 Safari `removed-20s` rounds the paint follows its ask by about
1 s (R+18.09→19.07, R+17.97→18.97 s) against at most 0.02 s elsewhere, unexplained.
