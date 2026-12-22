# CLIENT: the defence

Read: the skeptic page `docs/queue/COMPLEXITY-CLIENT/page.md` (in the ledger checkout); the code and docs of
`claude/release-v0` at `aa8e4958e` (detached at `/tmp/wt-rel`): `client/transport/downloader.js`,
`client/transport/ts/{frame-session,race-session}.ts`, `client/view/{clock,presets,view-worker,controller}.js`,
`client/transport/consumer.js`, `client/viewer/viewer.js`, and the evidence each row cites (`docs/ARCHITECTURE.md`,
`docs/CLIENTS.md`, `docs/decode/README.md`, `docs/adr/client-window-depth.md`, `docs/defaults.md`,
`docs/design/{delivery,client,README}.md`, `docs/client/evidence/{ask-model,cache-plan,what-a-view-asks-for,
ask-behind-a-decoder-queue,frame-clock-in-a-worker,full-screen}.md`, `docs/reviews/worker-flake.md`), and the history by
`git log -S` over all branches. Not read: other areas' pages, other skeptics' status files, the paths inventory (it is on
another branch). Nothing was run, built, timed or mutated. **Fixtures and limits:** every number below is its source's,
under its source's condition — 4-core cloud containers, headless Chromium 141–158 or Firefox 157, SwiftShader or software
decode, netem or a userspace relay, DBT volumes (`dbts_*`, `dbt12_ea1141`) or synthetic series; the phone numbers are
**one premium phone on one home Wi-Fi link** (`docs/design/README.md`); no radio, no Safari, no lossless-sourced breast
ultrasound anywhere. Arguments from code are **derived**; arguments from failure modes not measured are **theory**.

## Marks

| # | Mechanism | Mark | One-line reason | Experiment if any |
| ---: | --- | --- | --- | --- |
| 1 | The race | **skeptic holds** | the 4 004 ms it answers is real, but nothing in the product can reach it; `?client=ws` is the shipped fallback | — (wiring it in is a transport question, `docs/transport/design.md:88`) |
| 2 | `startOnNeed` | **only an experiment tells** | the later net run (STARTAA) called it "a trade-off, for the owner", not refuted; its gain is a phone's energy, unmeasured | one phone, `dbts_b1`, `need` vs today interleaved: decoder CPU and fill; defence if fill ≤ ×1.01 and decoder CPU ≤ ×0.90 |
| 3 | Clock lab sources | **skeptic holds** | their harness was reverted 2026-11-19; no caller passes `raf`, `channel` or `wait`; their tests flaked | — |
| 4 | Preset aliases, `?view=` refusal | **defence holds** | the skeptic's own grep hits: three `lab/` scripts that produced evidence still use `?window=v0`, `?fill=0`, `?view=worker` | — |
| 5 | Progress throttle | **only an experiment tells** | the design bound (the page thread hears O(time), not O(frames)) is theory; the only measured effect is a check flake | the skeptic's: throttle on/off interleaved, page main-thread busy time, on a small-frame cine (`us_liver`); defence if off costs ≥ 1 % busy |
| 6 | Per-ask waiter 15 s | **defence holds** | the stall watch doubles and never resets: after its third firing it waits 24 s, so the 15 s waiter becomes the product's first detector for owed asks | — (a test can pin it: four stalls in one downloader) |
| 7 | Keep-ahead | **defence holds** | it is the *wider* and *whole-series* presets the owner decided on 2026-12-11; the skeptic's own rule forbids proposing against them | §14.7 O1/O6 decide a default, not existence |
| 8 | Level delivery | **only an experiment tells** | the fill comparison is an exact fill against a lossy one; derived crossovers put level ahead of view on the phone from 97 Mbit/s, a Wi-Fi rate | one phone on Wi-Fi, `dbts_b1`, view vs level interleaved: first picture and time to every frame exact |
| 9 | `readMin` | **only an experiment tells** | −38 MB renderer peak a fill matters where a phone kills tabs; off, it earns nothing until the owner's trade is made | one phone, `dbts_b1` fill, 16 KB on/off: renderer peak and re-dials on a real radio |
| 10 | `recycleAtBytes` | **only an experiment tells** | decided kept (C10); the failure it stops (every iPhone freezing at 16 MB) is read from the bug, not reproduced | one iPhone 61 MB fill on/off (the skeptic's) |
| 11 | Two queues, `promote` | **only an experiment tells** | derived: in a decode-bound fill one FIFO puts an ask behind every queued fill frame; no number on file | the skeptic's, on AV1 4× `dbt12_ea1141`; defence if one FIFO's ask wait ≥ ×1.2 |
| 12 | `askDepth` 4 | **defence holds** | the skeptic's replacement ("a fixed depth from the measured D_min") is what 4 is; D 2 → 4 measured 8.00 → 8.50 Mbps | — |
| 13 | Memory window 256 MiB | **defence holds** (the bound) | a bound stops a tab death (`dbts_b1` decodes to 812.5 MiB); the number is assumed, the bound is not optional | the number: the skeptic's tab-kill sweep |
| 14 | Coded-frame cache | **defence holds** | owner-decided (`docs/defaults.md:174`); on the phone a reopen took 16 of 16 frames from the cache, none from the wire (M) | the skeptic's revisit on a phone link decides speed only |
| 15 | Dispatch-rig duplicate clauses | **only an experiment tells** | three of the seven pairs were already mutated and the record leans the skeptic's way; four are unmutated | the skeptic's per-pair mutation, the four left |
| S1 | Telemetry | **defence holds** | owner-decided (2026-12-04, 2026-12-18); the only instrument that can bring the phone-on-wireless numbers every row here lacks | — |
| S2 | `?strip=1`, `?overlay=1` | **defence holds** (weak) | overlay owner-decided (2026-11-09); strip is how `check.mjs --strip` (the gate's viewer check) sees what the cache keeps | — |
| S3 | Touch gestures, tap mode | **defence holds** | on the product's device a finger is the only input; owner-decided 2026-12-03 | a phone sitting (the skeptic's) tests fit, not need |
| S4 | Full screen | **defence holds** | the owner's word (Amendment 16) for what it gives a small screen; 18 lines | — |
| S5 | `?series=` and the list | **defence holds** | the skeptic itself: required for more than one series; the regex refuses path tricks | — |
| S6 | `CLOSE_DEADLINE_MS` 1 s | **defence holds** | a number is on file: before it, one renderer thread and 2.5 MB leaked per closed client (M) | — |

## Arguments

### 1 · The race
* **Added by** `823d52d7f` (2026-09-25): "race-session.ts dials both and keeps the first ready"; its header gives the
  reason: "a network that swallows UDP makes a QUIC dial wait out Chrome's four-second handshake timeout before it fails".
* **Measured by** `docs/ARCHITECTURE.md:1853–1856`: a swallowed datagram rejects the dial in **4 004 ms** (M, headless
  Chromium, 6 rounds) — "the realistic cost is **four seconds of blank viewer**"; source: "Chrome's field data puts it
  near 5 %". On loopback WS wins 57–58/60 (M); on a link QUIC "should win by one — not measured".
* **Case missed:** a phone on guest Wi-Fi that drops UDP: four blank seconds a dial, and again on every re-dial.
* **Against the defence:** no page reaches the race (`CLIENTS.md:116`), and the loopback result is a hazard: where the
  race picks the WebSocket, the reader loses independent streams for nothing.
* **Before it:** no defect; the gap it was built for (an automatic fallback) is still open in the product.
* **Mark: skeptic holds** for code no page can select.

### 2 · `startOnNeed`
* **Added by** `ff836e9f3` (2026-10-11): "one decoder at the start, more when frames stay queued, none retired".
* **Measured by** STARTMEASURE (`docs/decode/README.md:3101–3121`, M, Chromium 141, 4-core container): fails its container
  rule on two full-field 4× cells. **Then** STARTAA (`:3290–3297`, M, n 24, 100 Mbit/s): wake-ups ×0.20–0.43 in every
  cell, decoder CPU ×0.89–0.96 at 4×; "**Verdict: a trade-off, for the owner** — the decode-bound fills lose by up to a
  few percent where measurable, the decoders' work falls by a third to four fifths".
* **Case missed:** a phone's battery and heat while a radiologist reads DBT; the rule itself says "energy is a phone's".
* **Before it:** its predecessor `followQueue` lost frames (`066f8b83c`), not it.
* **Mark: only an experiment tells.** "Its own run refuted it" reads the first run; the net run made it the owner's trade.

### 3 · Clock lab sources
* **Added by** `fc20f75a7` (2026-10-30): "the seven arms in the view worker and the lab page, the pre-registered score".
* **Measured by** nothing: `frame-clock-in-a-worker.md:12`, "nothing timed as a result; its arms, page, driver and README
  removed 2026-11-19". The view worker's measured cine (0 % late vs 20–21.5 %) ran on the product's `timeout`.
* **Case missed:** only `raf` logs a vsync time, the one claim a 60 Hz phone display could need (theory).
* **Since:** their tests failed "1 in 60 runs quiet and 23 in 60 with the cores loaded" (`:192`, `7c88e49a`) — a cost.
* **Mark: skeptic holds.** The only callers pass `"timeout"` (`viewer.js:138` by default, `lab/viewer/levers.js:83`).

### 4 · Preset aliases and the `?view=` refusal
* **Added by** `104c85af3` (2026-12-11) and `0c2dd9df5` (2026-12-02, "one view, the view worker"); no body.
* **Measured by** nothing, and none is needed: the claim is that old links still run the arm they name.
* **Case missed:** the skeptic's experiment is already answered: `lab/window-v0/jump.mjs:31,121` (`&window=v0`,
  `&fill=0`), `lab/ranked-deep-cause/run.mjs:128` and `lab/asks-first/run.mjs:109` (`?view=worker`). Those scripts made
  §12.14's and the ranked streams' evidence, and a rerun "adds a dated section" (CLAUDE.md). The refusal is a measurement
  guard: an old `?view=page` link would otherwise silently run the worker view and file its numbers under the wrong arm.
* **Mark: defence holds**, until those scripts move to `?preset=` (≈5 lines there against ≈5 here).

### 5 · Progress throttle
* **Added by** `95b68d8a3` (2026-10-28), the view worker's first commit; no stated reason for 100 ms.
* **Measured by** nothing for its benefit; `frame-store-owner.md:151` states it as the page thread's bound ("0; a
  `progress` at most every 100 ms"). Its one measured effect is a check flake: "1 in 100" (`worker-flake.md:17`).
* **Case missed (theory):** small-frame cines (`us_liver`, 257 kB a frame) on fast Wi-Fi arrive at tens a second; the view
  worker exists to keep the page thread free for touch, and a message per arrival is a task per arrival.
* **Before it:** nothing broke; the flake was the check's, fixed in `a75d1e56f`.
* **Mark: only an experiment tells**; the prior leans the skeptic's way (a message costs microseconds).

### 6 · Per-ask waiter, 15 s
* **Added by** `565a00b65` (2026-08-23, "fix(transport-wasm): timeout stale Media-complete waiters", no body) and
  `fc01a7cf4` (the TS client); timed from the last byte since `bbb645cb3` (2026-09-24).
* **Measured by** `ARCHITECTURE.md:1685–1689`: timed from the ask, 4 of 6 failed at 15.0 s; from the last byte, 6/6 in
  31.2 s (M, relay, 700 kbit).
* **Case missed (derived, from code):** the stall watch is not a fixed 3 s. `downloader.js:601` doubles `quietMs` at each
  firing and `:786` sets it once, at start, so after three firings in one downloader's life it waits **24 s**, past the
  waiter's 15 s; from then on a `FrameTimeoutError` is what calls `lost(true)` (`:506`). Stalls do repeat in one session:
  "3 stalls: 3.8, 6.8, 12.8 s at 40" (`ARCHITECTURE.md:1749`, M, the emulated iOS stall); a false re-dial in 3 of 7 radio
  fills (`:1679`, M). A phone reading for minutes on a lossy link is that case. It is also the only bound on a session
  used without the downloader (the contract, the lab's session scripts).
* **Mark: defence holds.** Not shadowed: it is the live detector once the watch has backed off.

### 7 · Keep-ahead
* **Added by** `f821615d8` (2026-12-02), "keep-ahead behind ?window=v0 (ask-model.md §12)"; made the presets' `keepMs` by `104c85af3`.
* **Measured by** `ask-model.md` §12.14 (M, 4-vCPU container, SwiftShader, relay): J3 ×0.73 LTE / ×0.57 LOSS; J1 ×3.51 / ×4.59.
* **Case missed:** *whole-series* is the reader who wants the study on the device before walking into a dead zone (R7 "the
  link dropping", `cache-plan.md:1000`, theory). And J1's loss is the carrier's: "everything written into the send window,
  up to Chromium's 6 MiB receive credit; V puts the keep part there" (`ask-model.md:1024`); ranked streams cut a jump
  during the fill to ×0.15–0.57 (M, same row). It lost to its implementation's transport, not to keeping ahead.
* **Decided:** `docs/defaults.md:165`, "the owner, 2026-12-11 (VIEW-DK-BUILD): four presets". The skeptic's "drop the two
  presets that use it" proposes against a decision its own preamble says it will not.
* **Mark: defence holds.**

### 8 · Level delivery
* **Added by** the FIT-SWITCH build (PR 474, merged 12-03) on the owner's Amendment 3, `docs/design/delivery.md:22`: R is
  shown "where the frame is about two times the screen or more".
* **Measured by** `client/README.md:278–283` (M, one 4-core host, software GPU, relay): first picture ×0.59 CLEAN, ×0.92 LTE on `dbts_b1`.
* **Case missed:** "fill ×1.58 to ×5.18 slower" compares level's **exact** fill to view's **lossy** one (`delivery.md:58`:
  "its fill of exact frames ×1.58 and ×5.18 of V's lossy fill"); level ends with every frame exact, view with only those
  asked. On the phone, V turns decode-bound at 77 Mbit/s and R beats it from 97 (`delivery.md:51`, **derived** from
  measured decodes) — a home Wi-Fi rate, the product's case.
* **Before it / in it:** `a6512f3a0`, `0daa8d802`, `c50a881d0`. Against the defence: "The deploy image serves no level series" (`:77`).
* **Mark: only an experiment tells.**

### 9 · `readMin`
* **Added by** `9f906c002` (2026-10-01): "an opt-in BYOB read path (readMin) that reads each frame straight into its wire buffer".
* **Measured by** `CLIENTS.md:396–405` (M, workstation Chrome 148, 24/12 rounds): downloader CPU −97 ms, renderer peak −38 MB a fill.
* **Case missed:** memory is a phone's hard limit: the phone "ran 9.3 GB into swap in round 2's memory cell"
  (`docs/design/README.md:56`, M, the cause not attributed there). −38 MB is ~2 decoded `dbts_b1` frames.
* **In it:** `4019518ad` (a cut frame not named), lost at `dd681539d`, restored `f157a8c23`.
* **Mark: only an experiment tells**; its liveness cost (< 44 kbit/s re-dialled) is on file, a phone's gain is not.

### 10 · `recycleAtBytes`
* **Added by** queue row 105 (`c112a771b`, 2026-10-01): "the recycle before WebKit's 16 MB stall".
* **Measured by** `ARCHITECTURE.md:1749–1761` (M, lab relay): +22 500 → +2 120 ms at 40 ms; +8.5 % of a healthy fill.
* **Case missed:** none the skeptic did not name; the failure is a freeze "on every iPhone, on a good network" (source,
  WebKit bug 319818), so it is judged by that failure, and it ships off, so the 8.5 % is paid by no one today.
* **Mark: only an experiment tells** (decided kept, C10; the skeptic's iPhone fill settles it).

### 11 · Two queues and `promote`
* **Added by** `7b13f0991` (2026-09-16, "one downloader worker, beside today's path"), with the downloader; no stated reason.
* **Measured by** nothing for the split. The step past it was: an ask jumping one decoder's queue cut its decoder wait
  ×0.76 at AV1 4× (M, `ask-behind-a-decoder-queue.md:41`, 4-core host, CPU throttle; "not resolved on this host").
* **Case missed (derived):** the view is AV1 and decode-bound on the phone above 77 Mbit/s (`delivery.md:51`); with one
  FIFO an ask waits behind every queued fill frame, each adding about T ÷ decoders (T ≈ 340 ms at that run's 4×,
  `ask-behind-a-decoder-queue.md:48`). Twelve lines.
* **Mark: only an experiment tells**; theory predicts the defence.

### 12 · `askDepth` 4
* **Added by** `51d6c4f46` (2026-10-29), "the controller decides what, the store decides from where".
* **Measured by** `adr/client-window-depth.md:101–108`: D_min 2–5, 6/6 within ±1 (M, netem, 10 Mbit); `:115–116`:
  "depth past the optimum costs no throughput … 7.00, **8.00**, **8.50** and 8.50 Mbps at `D` = 1, 2, 4, 8" (M, RTT 60,
  250 KB, the shared stream).
* **Case missed:** 4 beats 2 by 6 % at RTT 60 and costs only miss latency; it sits inside the measured D_min band (2–5)
  across the grid. A fixed depth from D_min, the skeptic's replacement, is this.
* **Mark: defence holds.**

### 13 · Memory window 256 MiB
* **Added by** `4cc8df2b3` (2026-11-23): "a budget of the whole frames of the series that fit in 256 MiB".
* **Measured by** nothing for the number ("Assumed", `what-a-view-asks-for.md:152`); the owner asked for a bound ("The
  memory limit was my idea", `:156`).
* **Case missed:** judged by the failure it stops: `dbts_b1` decodes to 812.5 MiB (`:37`); "a tab over a phone's limit is
  killed" (`:91`, theory); a phone already ran 9.3 GB into swap in a memory cell (M). A fixed count is not simpler and is
  wrong across modalities: 16 `dbts_b1` frames are 260 MiB, 16 `us_liver` frames about 15 MiB (derived).
* **Mark: defence holds** for a bound in bytes; the 256 is the skeptic's experiment.

### 14 · Coded-frame cache
* **Added by** `bb7285c29` (2026-12-01): "coded frames kept a file a frame in OPFS, memory where refused".
* **Measured by** on the phone (M, one phone, home Wi-Fi, 12 pairs): "a reopen took its window's 16 frames from the cache
  and none from the wire" (`docs/design/client.md:237`). In session, without it, a scroll down `dbts_b1` and back asks "up
  to 35 of 50 frames twice, ×1.7 the series' bytes" (`cache-plan.md:994`, derived).
* **Case missed:** the skeptic counts only a reopen; the DBT reader's drilling sawtooth refetches within a session, and
  bytes over a phone's radio are battery and a data plan (R3, theory). Against it: a cache read "slower by ~150–200 ms on
  LTE" (M, not diagnosed) and the phone's scroll stall (`cache-plan.md:1625`, M), which `serveKept` answered.
* **Decided:** `docs/defaults.md:174`, the owner, Amendment 2.
* **Mark: defence holds.**

### 15 · Dispatch-rig clauses that `downloader.test.mjs` also holds
* **Added by** the conformance rig over many rows; no single stated reason.
* **Measured by** `ARCHITECTURE.md:659–663`, a per-pair mutation for three of the seven already: "no `onerror` → the crash
  checks fail (Node and both engines)"; "no `arm` on dispatch → the hang check fails (Node; the rig's hang still fires
  off the first frame's `done`)"; "no attempt cap → the lost-twice check fails (Node and both engines)".
* **Case missed:** the rig is the only proof that the Node fakes model the engines (a real worker's `onerror` does fire in
  Chromium 141 and Firefox 157); `7ecf830de` (a BYOB cut, rig only) is a class Node cannot see. But on file none of the
  three pairs caught a mutant the Node test missed, and in one (hang) the rig caught less.
* **Mark: only an experiment tells** for the four unmutated pairs; the three on file lean the skeptic's way.

### S1–S6 · The small ones
* **S1 Telemetry.** `docs/defaults.md:87,169`: the owner, 2026-12-04 and 2026-12-18 ("a user's yes is the only switch the
  client's telemetry has"). Every speed row above lacks a phone-on-wireless number; this is how one arrives. **Defence holds.**
* **S2 Strip, overlay.** Overlay owner-decided (`defaults.md:166`). Strip: `e8ae9409b` (2026-12-03); `check.mjs:7`, "a
  reopen on demand whose `?strip=1` shows the frames not asked as kept" — the gate's view of the cache. **Defence holds,
  weak**: a test hook kept in the product.
* **S3 Touch, tap mode.** `8b7a30166` (2026-12-03); `docs/client/design.md:126`, Decided, the owner, 2026-12-03. A phone has
  no wheel or keys. **Defence holds.**
* **S4 Full screen.** `full-screen.md:3–5`: "full screen is wanted in the viewer, for what it gives a small screen". **Defence holds.**
* **S5 `?series=`, the list.** Required, in the skeptic's own words. **Defence holds.**
* **S6 `CLOSE_DEADLINE_MS`.** `91ecaf7e3` (2026-09-24): "close() terminates the downloader when it answers, or after 1 s if
  it never does … the leak priced by lab/worker-leak: one thread and 2.5 MB per closed client". `ARCHITECTURE.md:1105–1107`
  (M, Chromium 141): 40 clients took the renderer "from 10 to 50 threads and 106 to 206 MB". **Defence holds.**

## Numbers corrected

| Where (page, row) | Said | Correct | Source quoted |
| --- | --- | --- | --- |
| skeptic, row 2 | "none needed: its own run refuted it" | the net run's verdict is a trade-off for the owner | `docs/decode/README.md:3295`: "**Verdict: a trade-off, for the owner** — the decode-bound fills lose by up to a few percent where measurable, the decoders' work falls by a third to four fifths" |
| skeptic, row 6 | the stall watch "fires at 3 s when survival is on" | 3 s at first, doubled at each firing, never reset: 24 s after three | `downloader.js:601` `quietMs *= 2;`, `:786` `quietMs = deadlines.stallMs;` (once, at start); `ARCHITECTURE.md:1749`: "3 stalls: 3.8, 6.8, 12.8 s at 40" |
| skeptic, row 12 | "the 4 itself: no number on file" | D 2 → 4: 8.00 → 8.50 Mbps | `adr/client-window-depth.md:115–116`: "7.00, **8.00**, **8.50** and 8.50 Mbps at `D` = 1, 2, 4, 8" |
| skeptic, row 14 | the experiment "a reopen … on a phone link", as if none ran | a phone reopen is on file | `docs/design/client.md:237`: "On one phone over home Wi-Fi a reopen took its window's 16 frames from the cache and none from the wire (**measured**, 12 pairs" |
| skeptic, row 15 | "no message says which of the seven pairs caught something the other missed" | three pairs were mutated: none caught by the rig alone, hang by Node alone | `ARCHITECTURE.md:661–663` (quoted in §15) |
| skeptic, small | `CLOSE_DEADLINE_MS` under "No number on file" | the leak it stops is measured | `ARCHITECTURE.md:1105–1106`: "**one renderer thread and 2.5 MB resident per client**" |
| skeptic, row 8 | "the fill ×1.58 to ×5.18 slower" | the numbers are right; the comparison is an exact fill against a lossy one | `docs/design/delivery.md:58`: "its fill of exact frames ×1.58 and ×5.18 of V's lossy fill" |

Checked and found right: row 1 (57–58/60, `ARCHITECTURE.md:1892`), row 2 (×0.86–0.95, 11/15), row 3's quote, row 5
("1 in 100", "a count that lagged"), row 6 (4 of 6 at 15.0 s, 6/6 in 31.2 s), row 7 (×0.73, ×0.57, ×3.51, ×4.59),
row 8 (×0.59, ×0.92), row 9 (−97 ms, −38 MB, 44 kbit/s), row 10 (+22 500 → +2 120, 8.5 %), row 13 ("Assumed"), row 14
(10 of 96, ×1.06, 2 003 → 763, 23.2 MB, ~150–200 ms). In the evidence the defence relies on, no wrong number was found;
the phone's "9.3 GB into swap" (`docs/design/README.md:56`) is quoted without its cell's conditions, which that file
does not give.
