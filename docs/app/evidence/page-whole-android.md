# The page kept whole, built once on Android: does the smallest app do what was counted?

*Protocol pushed 2026-12-26 by one session before any counted run; the results below it are added as they land.
Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (an emulator or a runner shows behaviour and
order; no time from one is a phone's, and times are quoted only between arms interleaved on one machine).*

## The decision

[`page-kept-whole.md`](page-kept-whole.md) says, by reading and counting, that the app that keeps our page whole and
makes only the transport native is about 285 lines of Rust and 120 of Kotlin, and that no line of the page's network
code changes. This trial builds §6 steps 2 to 5 of that page as lab code.

| outcome | leads to |
| --- | --- |
| it does what steps 2 to 5 list, near those counts | the count and the list are facts, and the S23 is next |
| it does not | the step that grew, by how much, and what the page must change |

**Step 1 is not built here** (the server naming a series on a raw QUIC connection). The lab's present way is used: the
server serves one series, `--series`, and the transport file names it by being the only one.

**Predictions** (from `page-kept-whole.md`, *theory*), each with what refutes it:

* The relay as a library, with a start and a stop, leaves `lab/loopback-relay`'s own runs as they were. *Refuted* if a
  fill or the asks of `run.sh` stop being exact through it.
* The page's two doors refuse a dialler without the launch's key: the page server without the cookie, the relay
  without `key=` in the upgrade's query; the web view's own page loads. *Refuted* if a raw request from another
  Android user (`adb shell`, uid 2000) is answered, or if the page fails to load with the key (the WebView does not
  send the cookie to its loopback origin, on a page load, a module worker's import or a fetch).
* With the server's UDP dropped, the relay gives up QUIC at 1 s and carries the same frames over the server's
  WebSocket; the network is remembered, so the next session on it does not wait. *Refuted* if the first frame waits
  near quinn's 30 s, if a frame differs, or if the second session waits the deadline again.
* At a change of the default network the relay ends every page session and the page re-dials and asks again what it
  is owed (the rule `RECONNECT-KEEPS-DEAD-WIFI` kept: every owed frame asked on the new connection; here the page's
  own downloader asks it, and no old connection is kept). *Refuted* if a slice asked after Wi-Fi is lost with mobile
  data up does not paint, or paints only after a QUIC idle timeout.
* The app sent home for 60 s and brought back shows the page as it was and answers the next ask. *Refuted* if not.
* Counts: Rust near 285 for the shared library and about 20 for the JNI, Kotlin near 120. *Refuted* past about
  1.25 × either.

## Protocol

*Fixtures.* `scripts/demo-series.sh`'s first set, `dbts_a1` (the `link-ring-lean` workflow's series), served by
`series-server --raw-quic --websocket` on the runner; one API 36 x86_64 Google APIs emulator on GitHub's
`ubuntu-24.04` runner with its own WebView; the runner's host reached at `10.0.2.2`. On the host, the relay's own
checks use `gen_live_cell_fixture.sh`'s 64 frames of 256 KiB. No phone; the emulator's "mobile data" is its emulated
radio, its Wi-Fi the emulated access point (`lab/session-survival/emulator_networks.py` reads the default).

*The relay on the host* (`lab/page-whole/relay_checks.sh`, root for one `iptables` rule): `run.sh` of
`lab/loopback-relay` (one round, one cell, 200 Mbit/s 20 ms), then: an upgrade with no key, a wrong key, the key
(403, 403, 101); a 64-frame fill over QUIC; the server's UDP port dropped, two fills on one relay (the first by 3 s,
the second by 0.9 s, both the same bytes as over QUIC); the relay given no pin, refusing the lab's certificate.
Mutants, each a one-line edit that must fail a named check: the key not checked; the deadline at 30 s; the network
not remembered.

*Added 2026-12-26 after the setup run (51903142548, one round, not counted), before the counted run:* the setup run's
background visit showed the relay's QUIC connection ended by quinn's 30 s idle timeout while the page sat quiet, so the
next ask paid a re-dial. The relay now pings every 15 s (*theory*: Chromium's QUIC pings an idle connection with open
streams at 15 s, `kPingTimeoutSecs`, not read here at a tag), and the host checks gain one: a fill, 40 s quiet, then
frame 0 asked on the same session, with its mutant (no ping). The setup run also found the doors' no-cookie requests
unread (a shell variable unset): fixed, nothing else changed.

*The app on the emulator* (`.github/workflows/page-whole-android.yml`, `lab/page-whole/android/run.sh`), rounds
interleaved in a seeded order:

1. **fill**: the page's check, `?check=1&deadline=300`: every frame exact and drawn.
2. **on demand**: `?check=1&deadline=300&preset=on-demand`: the check's on-demand steps, every frame exact.
3. **doors**: while the page is open, from `adb shell` (another user): `GET /client/viewer/index.html` and
   `GET /wt/dev-transport.json` on 47200 with no cookie, a WebSocket upgrade on the relay's port with no key: each
   refused (403); the same three with the right cookie or key are answered only when given by the app. The relay's
   port is read from `/proc/net/tcp` by the app's uid.
4. **UDP dropped**: the server's UDP port dropped on the runner, then the **on demand** visit: exact, and the
   first picture's time (drive.js's `first`, from the page's load to frame 1 painted) beside the same visit with
   UDP passing, interleaved; and the relay's log naming the WebSocket.
5. **Wi-Fi lost**: the page on demand, frame 1 painted, Wi-Fi disabled with mobile data up, slice 20 asked; Wi-Fi
   back, slice 40 asked: each painted, the relay's log naming the change.
6. **Background**: the page on demand, its first steps, the app sent home for 60 s and brought back, the middle
   slice asked: painted.

Mutants on the emulator, each an APK built with one edit: the cookie never set (the page must fail to load: the check
times out with nothing drawn); the network callback not registered (step 5's slices: what happens is recorded, not
predicted; the relay's socket is unbound and the kernel may reroute it, so it may recover through the server alone).

*Counts.* At the commit named in the result, lines not blank and not comments, Rust cut at `#[cfg(test)]`, by the
commands of `page-kept-whole.md` §4. The lab's visits (`Lab.kt`) are counted apart from the app.

## Results

### The relay on the host (measured, this container, 2026-12-26)

At `2531bcf82`'s relay (the page pushed with it; run after the push). Raw rows: `lab/page-whole/rows/relay-host/`.
One Linux container, loopback, the release build; no link impairment but `run.sh`'s own.

| check | got |
| --- | --- |
| `lab/loopback-relay/run.sh`, one round, 200 Mbit/s 20 ms: the page's `ws` client through the relay beside its own WebTransport | fill 128 of 128 and asks, checksums equal to WebTransport's (3692639247, 1876743049): unchanged |
| upgrade with no key, a wrong key, the key | 403, 403, 101 |
| 64-frame fill over QUIC | 64 frames, SHA-256 `0a7cb7f6…` |
| UDP dropped, first fill on a new relay | the same SHA-256; first frame at 1033 ms from the dial (the 1 s deadline, then TCP and TLS on loopback) |
| UDP dropped, second fill on the same relay | the same SHA-256; first frame at 31 ms: the network remembered, one `no QUIC answer` line in the log |
| the relay with no pin against the lab's certificate | refused (`UnknownIssuer` in its log), no frame |

Mutants (`mutants/summary.txt`), each one line, each failing the check named: the key not checked fails
`key-none` and `key-wrong`; the deadline at 30 s fails both UDP-dropped fills and the once-asked count; the network
not remembered fails the second fill and the count. The CA path is shown only refusing; a server with a real
certificate is step 1's (the deployment), not run here.

### The app on the emulator (measured, run 51905674466 at `9eac7216b`, 2026-12-26)

Three rounds, the seven visits of each in its seeded order. Fixtures: `dbts_a1` (56 frames, HTJ2K), one API 36
x86_64 Google APIs image (`BE2A.250530.026.F3`), its own WebView 133.0.6943.137, SwiftShader; one `ubuntu-24.04` runner.
Raw rows: `lab/page-whole/rows/counted-51905674466/app.jsonl`. Every row below is behaviour or an order between arms
interleaved on that runner; none is a phone's time.

| visit | 3 rounds | what shows it |
| --- | --- | --- |
| fill (the page's check) | 56 of 56 exact, 3 of 3; **the paint read back one level off its CPU reference, 36 of 36 read-backs in these rows** (`worst` 1 in the rows, not reported here until 2026-12-27: §Why the paint is one level off) | the check's `received` and `exact`; the relay's log's last 40 lines (all `run.sh` keeps) hold no `no QUIC answer`; no session's `opened` line is among them, so QUIC rests on that absence |
| on demand (the check's on-demand steps) | 3 of 3 asked, 3 exact, 3 of 3 | the same |
| doors, from `adb shell` (uid 2000) while the page is open | **403** at both doors, 3 of 3: the page and the transport file with no cookie or a wrong one, the relay's upgrade with no key or a wrong one | the app's two listening ports found by its uid (10216) in `/proc/net/tcp`; the page itself loaded and filled, so the web view sent the cookie on the load, the module imports, the workers and the fetches |
| UDP dropped, on demand | exact, 3 of 3; the relay's log: `no QUIC answer in 1s`, then the server's WebSocket | |
| UDP dropped, first picture (drive.js, from the page's load to frame 1) | 2673, 2529, 2483 ms against 1268, 1456, 1187 ms with UDP passing: medians 2529 and 1268, about 1.26 s more | the 1 s deadline, then TCP, TLS and the WebSocket's upgrade to the runner |
| Wi-Fi lost with mobile up, then back | slice 20 painted after the loss (156, 208, 258 ms from the ask), slice 40 after Wi-Fi's return (465, 355, 306 ms), 3 of 3 | the relay's log: each change ended the page's session ("the network changed") and the page re-dialled: three sessions a visit |
| background 60 s, then the middle slice | painted, 3 of 3, but at 1544, 2126, 2073 ms from the ask, against 156 to 465 ms for the change visits' asks | the relay's QUIC ended by its idle timeout while the app was frozen (`connection lost: timed out`), read only when the page's ask failed on it; the page then re-dialled |

**The app's mutants** (run 51908043342 at `391cd450b`, one round, the counted run's own mutant steps having failed to
start: the last server still held its port, and the first edit was left in for the second; fixed, nothing else
changed; rows `lab/page-whole/rows/mutants-51908043342/`). The cookie never set: the page's load answered 403 and the
check timed out with nothing drawn, so the cookie is what lets the page in. The network callback not registered: slices
20 and 40 still painted (100 and 317 ms) on the visit's one relay session, never re-dialled. On this emulator noticing
changes nothing visible: its Wi-Fi and its radio leave through one NAT to the runner, so the server sees no new path,
and the relay's unbound socket follows the new default route. What noticing gives on a phone, where the address
changes, is the S23's to show.

**Isolation was not shown.** `crossOriginIsolated` was false on every visit: this WebView did not give the allowlist's
isolation (the `link-ring-lean` workflow installs a Chromium snapshot for it). The product starts without it
(`client/transport/consumer.test.mjs` `aPageNotIsolatedStarts`), which is what ran here.

**The return's cost is a defect of the relay** (derived from the log's order): the dead connection is noticed only at the
next ask, so the reader's first ask after a return waits a dial. Its fix: §The return's fix.

### Counts (derived, at `9eac7216b`)

By `page-kept-whole.md` §4's rule and commands, the Rust after `rustfmt`'s defaults as the estimate's 220 was. For
Rust: `git show 9eac7216b:<path> | sed '/^#\[cfg(test)\]$/,$d' | grep -vcE '^\s*$|^\s*//'`; for Kotlin:
`grep -vcE '^\s*$|^\s*(//|/\*|\*)'`.

| part | estimated | built | where it grew |
| --- | --- | --- | --- |
| Rust, shared: `lab/loopback-relay/src/lib.rs` | about 285 | **368** (1.29 ×) | the start/stop entry: about 10 estimated, 94 built (`Relay`, its state, `start`, `network_changed`, `stop`, the accept loop and the address parsing moved from the old `main`, whose 36 of CLI and loop the 220 held); the TCP path 43 against about 30 (its TLS and the web's roots share one 12-line `tls`); the deadline, the memory, the key and the change in `relay` 33 against about 23; the ping 2, the close-on-drop guard 6, the 403 5 |
| Rust, per system: `src/android.rs` (JNI) | about 20 | **54** | three entry points after `rustfmt`; the start's string arguments and its error path take 30 |
| Rust, the lab's: `src/main.rs` (the CLI) | in the 220 | 26 | |
| Kotlin: `MainActivity.kt` 74, `AssetServer.kt` 59, `Relay.kt` 9 | about 120 | **142** (1.18 ×) | the page server 59 against 36 + 3: its MIME table (13) moved in from the shell, and the made transport file and the cookie's parse (10); the shell 74 against 62 + 5 + 15 |
| Kotlin, the lab's visits: `Lab.kt` | not in the app | 82 | |
| the page (`client/`) | 0 | **0** | `git diff e97022228..9eac7216b -- client/` is empty |

## The return's fix (pre-registered 2026-12-26, before its counted run)

*The decision.* How the relay hands the page a live session at the return. The simplest form: the relay ends the
page's WebSocket as soon as the QUIC connection under it closes (`over_quic` waits on `connection.closed()` beside the
page's messages), so the page's session is already closed when the reader asks, and the downloader's rule that a
command after a closure re-dials (`client/transport/downloader.js` `live`) dials before the ask goes out, instead of
the ask failing first. No line of the page changes; nothing is removed but the failed ask. If the emulator refutes it,
the next form is the shell's `onResume` ending every session.

*Predictions (theory).* At the thaw quinn's idle timer is past due, so the relay's runtime closes the connection on its
first wake, before the page's ask has crossed the shell, the renderer and the worker. So, with the fix: (F1) the relay's
log has `ended: connection lost: timed out` for the page's first session **before** the return's
`from the page: {"op":"request_frame",...}`, and that ask is on a new session; (F2) the return's ask paints in under
700 ms, as the change visits' asks after a relay-ended session did (156 to 465 ms); without it (the parent): the ask on
the old session, then its failure, 1.5 to 2.1 s as above. *Refuted* if, in any fix round, the ask precedes the loss
(the timer not read before the ask: the `onResume` form is next), or the fix's time is not below its round's parent's.

*Protocol.* The workflow's `[return]` run: the `return` visit only, two relays built at one commit, the fix and the
parent (the fix with its `connection.closed()` arm taken out by `sed`: the same edit is the mutant), three rounds, the
two arms in an order seeded per round (`20261227 + round`), one APK built per visit. Read: the `after` ask's `ms` and
the relay's log order. On the host, `relay_checks.sh` gains `lost-ends-the-session`: a fill, the server's UDP dropped,
and the page's WebSocket must close within 90 s with no message sent (quinn's 30 s idle timeout after the last packet
heard; the rule drops only what reaches the server's port, so the server's retransmits still reach the relay and the
first try here closed at 45.2 s, past the 45 s first written: the bound was raised before any counted run); its
mutant is the same `sed`.

### Results (measured, run 51915619804 at `2f5a990f4`, 2026-12-26)

Fixtures as §The app on the emulator: `dbts_a1`, one API 36 x86_64 emulator (`BE2A.250530.026.F3`), WebView
133.0.6943.137, one `ubuntu-24.04` runner; the `return` visit, 60 s at home, then slice 28 asked. Arms in the order run:
fix, parent; parent, fix; parent, fix. Raw rows: `lab/page-whole/rows/return-51915619804/`. Behaviour and an order
between arms on that runner; no time is a phone's.

| arm | round 1 | round 2 | round 3 | the relay's log |
| --- | --- | --- | --- | --- |
| fix | 1555 ms | 1469 ms | 1534 ms | `ended: connection lost: timed out` 45.1 s after the page's last ask (3 of 3), **in the background**; the next session opened only at the return's ask, 16.5 to 16.7 s later; the ask on it alone |
| parent | 1470 ms | 1512 ms | 2022 ms | the ask on the old session at the return, the loss read in the same millisecond, a new session 0.6 to 0.8 s later, the ask again on it |

**F1 holds, and further than predicted:** the connection did not wait for the thaw. It ended while the app sat at home,
about 45 s after the page's last ask, as on the host (`lost-ends-the-session`, 45.0 s; the host check and its mutant:
`lab/page-whole/rows/relay-host-return-fix/`, and 10 of 10 on the runner). So the app's process ran in the background and
its pings went unanswered (*derived* from the log; why the emulator's network stopped answering a backgrounded app is
not read here). The failed ask is gone in 3 of 3.

**F2 is refuted.** The fix's times (median 1534 ms) are not below the parent's (median 1512 ms): above it in round 1,
below in rounds 2 and 3. What the reader waits for at the return is not the failed ask (it cost the parent 0.6 to
0.8 s of the page's own re-dial, by the log) but the new connection: in the fix's round 1, 0.24 s from the session's open
to the ask on QUIC, then 0.87 s to the frame's arrival from the server, on a connection with no history (*derived*:
which part of that 0.87 s is the new connection's congestion window is not split here). The change visits' 156 to
465 ms asked slices of another size, after a change that left the page awake; they are not this case's bound.

*Verdict, with its scope.* On one emulator: the relay now tells the page its connection is gone when it goes, so the
page's state is true and no ask is sent into a dead connection; it does not shorten the return. The return costs a
dial and a first frame on a fresh connection, about 1.5 s here, with either relay. What would shorten it is a
connection ready before the ask (dialled at the return, or kept alive in the background); both are a fix of their own
and a phone's measurement, not this one's.

## Why the paint is one level off (measured, runs 52053596982 and 52056130390, 2026-12-27)

*Decides* whether a reader on Android sees the grey levels the decoder made, and whether the viewer's exactness claim
holds there. Found by a review (*measured*): every Android read-back of the viewer's fill, in this page's counted rows
and in two other trials, has `worst` 1 against `lab/viewer/check-view.js`'s CPU reference; the iOS simulator's WebKit
0 of 64. Three causes were open (*theory*, simplest first): (a) the emulator's GL rounds the window pass's float-to-byte
write; (b) a value at .5 that a GPU may round either way; (c) WebView's compositor touching the canvas.

*How.* A probe page, `lab/paint-level/probe.js`, opened as a fourth visit of the plain shell (`paint`), interleaved with
the fill in a seeded order (3 and 3), workflow `android-paint-level`: the painter suite's 74 cells of
`client/paint/cells.mjs` through the painter, then each pass alone on its own context: (1) every byte b written as
b / 255 to an RGBA8 texture and to the canvas; (2) a texture of known bytes, uploaded, sampled at 1:1 by the place pass's
own shader, `LINEAR` and `NEAREST`, at four geometries; (3) the paint module itself on a 12-bit frame of the demo
series' size. The fill's read-backs now list their first differing pixels. Same emulator, image and WebView as above;
renderer "Android Emulator OpenGL ES Translator (Google SwiftShader)", DPR 2.625, canvas 1082 × 2273 device pixels.

| what | run 52056130390 (each paint visit the same) | reads |
| --- | --- | --- |
| the fill's read-backs | 4 of 4 `worst` 1, 33 to 3015 channel values differ; every listed one is the reference less 1 | the defect, reproduced |
| (1) b / 255 written, texture and canvas | 0 of 256 wrong, both | not (a) |
| the suite's cells at whole device pixels | 0 differ but the four `pan` cells (`worst` 1): their pan, 3 CSS px, is 7.875 device px at this DPR, not whole; local headless Chromium at DPR 2.625 gives the same four | the cells' frames, 80 × 48 at most, are too small to show it |
| (2) place, 64 × 64 texture: alone, inside a larger target, over its left edge | 0 wrong, `LINEAR` and `NEAREST` | |
| (2) place, 1142 × 1785 texture at −30, 244 in 1082 × 2273, the fill's geometry | **`LINEAR` 172 254 of 1 931 370 wrong by one; `NEAREST` 0** | the place pass's bilinear filter |
| (3) the paint module, 12-bit noise of that size, at 1:1 | `worst` 6, 2 292 756 of 9 837 544 values, as many up as down; every listed pixel samples its source at a texel's centre (.5, .5) | the same, larger where neighbours differ more |

*Verdict (measured, this emulator).* Not (a), (b) or (c): at 1:1 every device pixel's centre falls on a texel's centre,
where bilinear filtering must return the texel itself, and this GL returns a blend with a neighbour once the texture is
large: the texture coordinate it filters at is not exactly the centre. The window pass is exact; `NEAREST` is exact.
*Theory* (not isolated here): a coordinate carried at about 16 bits across the texture, 1142 / 65 536 ≈ 0.017 texel,
which is the size of blend that shifts a level where neighbours differ by 30 or more; whether texture size or target
size sets it was not separated. *Not measured:* any phone's GPU; local headless Chromium (SwiftShader through Vulkan)
is exact at the same geometry, and the iOS simulator is exact.

*Action.* The place pass depends on the GPU's filtering precision where the contract (`client/paint/README.md`) and
the reference compute bilinear in exact arithmetic. The fix takes the filter out of the GPU's hands: the place pass
fetches the four texels with `texelFetch` and weighs them by the reference's own formula from `gl_FragCoord`, with its
mutant and 12 fill visits; measured below (§The place pass's fix). Misses: one of the three `paint` visits of run 52056130390 timed out before its page loaded; run 52053596982's
three probe visits (before the geometry was added) agree with the rest. Raw rows: `lab/page-whole/rows/paint-52053596982/`,
`lab/page-whole/rows/paint-52056130390/`.

## The place pass's fix (pre-registered 2026-12-27, before its counted run)

*Decides* whether the viewer's paint equals its reference at 1:1 on a GPU whose filter coordinate is coarse, once the
place pass reads its four texels with `texelFetch` and weighs them by `reference.js`'s formula from `gl_FragCoord`
(`client/paint/paint-worker.js`, branch `claude/android-paint-place`) in place of the GPU's `LINEAR` filter.
*Outcomes.* Every fill read-back of the fix at `worst` 0 and the parent's still at 1: the fix is the cause's fix, its PR
goes to review. A fix read-back at `worst` > 0: the fix is not enough on this GPU; the differing pixels name what is
left. The parent's read-backs at 0 as well: the run cannot show the fix, and says so.

*Protocol.* Workflow `android-paint-level`, its trigger extended to the new branch: 21 visits of the plain shell in one
order seeded before the run (`random.Random(20261228)`): 12 `fill` on the fix, 6 `fill` on the parent's
`paint-worker.js` (`250603db18`, swapped in for that visit only), 3 `paint` (the probe, with a `FETCH` arm: the
viewer's own place shader at the probe's four geometries). Same emulator, image and runner as above.

*Predictions (theory).* The fix's 12 fills `worst` 0; the parent's 6 at 1 as before; the probe's `FETCH` rows 0 wrong at
all four geometries, `LINEAR` still 172 254 wrong at the fill's geometry (the GPU's filter is unchanged, only no longer
used); the paint module on the demo-sized frame `worst` 0. *Refuted by* any fix fill or `FETCH` row off by one or more.
Local checks before the run (*measured*, this container's headless Chromium, SwiftShader over Vulkan): `check.mjs`
every exact cell 0 at DPR 1 and 2, every fractional cell at most 1 (was up to 5); the mutant dropping the weights'
half-texel offset caught by 69 exact cells; the probe's `FETCH` rows 0 wrong, and under that mutant every pixel wrong.

### Results (measured, run 52063176083 at `47e0e42038`, 2026-12-27)

All 21 visits ran, none missed, in the pre-registered order. Same emulator image, WebView 133.0.6943.137, renderer and
canvas as above (`device.txt` in the rows).

| what | the fix | the parent's paint (`250603db18`) |
| --- | --- | --- |
| the fill's read-backs, `worst` | **0 in 48 of 48** (12 visits × 4) | 1 in 24 of 24 (6 visits × 4) |
| the probe's place rows at the fill's geometry, 1142 × 1785 at −30, 244 in 1082 × 2273 | `FETCH` 0 of 1 931 370 wrong, 3 of 3 visits | (`LINEAR` 172 254 wrong, `NEAREST` 0, the GPU unchanged) |
| the probe's place rows at the three small geometries | `FETCH` 0 wrong, 3 of 3 | |
| the paint module, 12-bit noise of that size at 1:1, `worst` | 0 of 9 837 544 values, 3 of 3 | 6 (run 52056130390) |
| the suite's fractional cells through the painter, largest `worst` | 1 | 5 (run 52056130390) |

The four `pan` cells stay at `worst` 1 on both: their pan is 7.875 device pixels at DPR 2.625, a fractional cell there,
not a whole one. *Local, this container's headless Chromium (SwiftShader over Vulkan):* `client/paint/check.mjs` every
exact cell 0 at DPR 1 and 2, every fractional cell at most 1 (was up to 5); the mutant dropping the weights' half-texel
offset caught by 69 exact cells, and under it the probe's `FETCH` rows wrong at every pixel.

*Cost (measured, the same container, interleaved: 4 runs of `check.mjs bench --rounds 10` each, seeded order, the
parent from a work tree at `250603db18`).* The worker's median ms per paint, the range of the four runs' medians:

| bench case | the fix | the parent |
| --- | --- | --- |
| 512² new frame | 5.74–6.12 | 5.34–5.58 |
| 512² window change | 5.21–5.73 | 4.68–4.97 |
| 4096 × 3072 new frame | 110.1–115.6 | 109.5–112.6 |
| 4096 × 3072 window change | 99.9–103.8 | 99.7–101.3 |

On this software renderer the fix costs about 0.5 ms a paint at 512², past the spread of either arm's medians; at
4096 × 3072 the window pass dominates and the arms overlap. SwiftShader runs the shader on the CPU, so four fetches and
the weights cost there what a GPU's texture unit would do for one filtered read (*theory*); no GPU's time was measured.

*Verdict (measured, this emulator).* The place pass's own weights make the viewer's paint equal its reference at 1:1 on
a GPU whose filter coordinate is coarse: the fill exact 48 of 48 where the parent's paint is one level off 24 of 24,
interleaved on one runner. *Scope:* one API 36 x86_64 emulator's GL translator and this container's SwiftShader;
*not measured:* any phone's GPU, and any time on a GPU. The second option (`NEAREST` at a whole scale and offset) was
not built: the rule on fixes allows it only if the first is slower by more than the bench's noise, which it is here by
about 0.5 ms at 512² on a software renderer, and it would leave every fractional view to the GPU's filter, which on this
emulator is 5 levels off at a fractional pan. Raw rows: `lab/page-whole/rows/place-52063176083/`,
`lab/page-whole/rows/place-bench-20261227/`.

## Verdict, with its scope

**The list holds; the Kotlin count holds; the shared Rust is 1.29 × its estimate, past the 1.25 × this page set.**
Built as lab code, steps 2 to 5 of `page-kept-whole.md` §6 do what that page lists on one emulator and one runner:
every frame exact in a fill and on demand, both doors closed to another user, UDP dropped carried over TCP after 1 s
and remembered, a lost Wi-Fi re-dialled on mobile data and back, a return from 60 s in the background painted. The page
changed in no line. The step that grew is the relay's start/stop entry (about 10 lines estimated, 94 built: the runtime,
the state the network's change needs, the accept loop and the address parsing it took over from the old `main`); the
JNI is 54 against about 20. Neither is the link, and the page must change nothing. Two defects were found and acted on:
the quiet session's 30 s idle death (fixed here, the ping, with its mutant) and the return's re-dial at the first ask
(§The return's fix). *Scope:* the emulator's two networks share one NAT to the runner, so a change there
is not a phone's change of address; no time here is a phone's; isolation did not take on this WebView; step 1 (the
series named on a raw connection) and the CA path against a real certificate are not built or run.

## Fixtures and limits

The series `dbts_a1` (56 HTJ2K frames) from `scripts/demo-series.sh`; one API 36 x86_64 Google APIs emulator, its
WebView 133.0.6943.137, on GitHub's `ubuntu-24.04`; the relay's host checks in this container and on that runner, with
`gen_live_cell_fixture.sh`'s 64 frames of 256 KiB, loopback. Three rounds; times only between arms interleaved on that
runner. The doors were tried by uid 2000 (`adb shell`), not by a second app. Counts at `9eac7216b`.

## In plain words, for the owner

We built the small app that keeps our viewer page as it is and makes only the network part native, as a lab trial on
the Android emulator. It works as the plan said: every picture arrives exact, a network that blocks the fast
connection falls back to an ordinary one after one second (and remembers that network), losing Wi-Fi with mobile data
up keeps the viewer going, and coming back from the background works. Other users on the phone cannot read from the
two small servers inside the app: each start makes a fresh secret that only the app's own page holds. Not one line of
the page changed.

It is a little bigger than counted: about 370 lines of shared Rust instead of 285, and about 140 of Kotlin instead of
120. The extra Rust is the part that starts, stops and watches the network, not the connection itself.

Two things were wrong and are dealt with. A connection left quiet for 30 seconds died; it now sends a small ping every
15 seconds. And after the app sat in the background, the first picture asked for waited about 1.5 to 2 seconds for a
new connection. A first fix made the inside of the app notice the lost connection at once, so nothing is asked into a
dead line; it did not make that wait shorter, because the wait is the new connection itself. Making it shorter needs
the connection ready before the reader asks, which is the next fix. Nothing ran on a real phone: the S23 is next.

On the emulator the picture was one grey level off in places. The cause was the graphics chip's own smoothing, which
on that emulator mixes in a little of the neighbouring dot even where it should not. The viewer now does that
smoothing itself, by the same sum our reference uses, and the emulator's picture is now exact every time (48 of 48
checks), where the old way was off in 24 of 24. It costs about half a millisecond a picture in a software renderer; on
a real phone's graphics chip it should cost about nothing, but that is not measured yet.
