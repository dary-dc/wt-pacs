# What the client's mechanisms earn: the skeptic's page

Row COMPLEXITY-CLIENT of `docs/queue-measure-2026-12-22.md`, by §The skeptic's brief. 2026-12-22. Read, not run: nothing
was built, timed or mutated here, and no code was edited. **Tree:** `claude/release-v0` at `aa8e4958e` (the release's tip at
the row's start and at its end). **Areas:** `client/viewer`, `client/view`, `client/transport`, `client/contract`.

**Not repeated.** `docs/paths-inventory.md` (PR 595, read at `claude/product-lab-boundary`) already lists the client's
switches C1–C15 and the product/lab crossings B9–B11 with their labels; `docs/queue/COMPLEXITY-AUDIT-report.md` the module
sizes; `docs/reviews/` the demo and worker checks. Where a mechanism here is one of those, its row cites the inventory's
number and adds only what it **earns**. A mechanism the owner has already decided to keep (inventory **decided**) is
listed with its earnings, never proposed against.

**How it was found.** Each file of the four areas read for caches, buffers, retries, deadlines, fallbacks, options,
state machines, messages and checks (three read-only reading passes, one per area, then each number below checked
against its source line by this session). **Cost** is code lines read off the functions (≈, not `wc` of the
mechanism alone), the test lines that name it, the states or options it adds, and the commits whose message names a
defect in it. **History caveat:** the release branch re-imports every client file through merges (`f54a4feea`,
`38727f37d`, `59911d707`, `83d56fb8c`), so `git log -S` and path-limited `--grep=fix` land on imports; defects were found
by commit subjects over all branches and by the docs' dated corrections, and a defect fixed before an import may be missed.
"None found" means that search found none.

**Labels**, as each source gives them: *measured* (M), *derived* (D), *theory* (T), *assumed*, *source*. Every
benefit's condition is named; **none of the client's numbers was measured on the product's real case** (a phone on
wireless, breast ultrasound and tomosynthesis): the hosts are 4-core cloud containers, headless Chromium (Firefox 157
where named), software decode or SwiftShader, netem or a userspace relay, DBT volumes `dbts_*` or synthetic studies.
Ultrasound fixtures are lossy-sourced (`docs/FIXTURES.md`) and enter no number here.

## The ranked rows (cost over benefit, highest first)

| # | mechanism | what it does | cost | benefit on file (label, condition) | guards | simplest replacement, what is lost | cheapest experiment |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | **The race** (`transport/ts/race-session.ts`, inventory C2) | dials QUIC and a WebSocket at once, keeps the first ready | 40 product + 136 `contract/race.ts` + bundle entry and two absence-check scans; 5 clauses; no defect found | `docs/ARCHITECTURE.md` §The TCP fallback: "QUIC should win by one — not measured"; WS won loopback races 57–58/60 (M, loopback, not a link). **No caller:** only `client/contract/adapters.ts:46` loads it; no page option selects it, no `lab/` script (`docs/CLIENTS.md:116`, "2026-12-21") | dead session where UDP is blocked — but the product never reaches it; the product's fallback is `?client=ws` (C1) | delete the file, `race.ts`, `raceImpl`, the build entry; lost: an opt-in no one can opt into | `scripts/gate.sh --quick` with it removed: only the five race clauses should go |
| 2 | **`startOnNeed`** (`downloader.js:189-201`, lab flag, off) | starts one decoder, adds one when frames queue | 13 + 33 test lines (`downloader.test.mjs:286-318`); 1 flag; its predecessor `followQueue` lost frames (`066f8b83c`) | `docs/decode/README.md` P-START: decoder CPU ×0.86–0.95 (M) but the fill **fails its own rule** (full-field 4× within ×1.01 in 11/15; M, Chromium 141, 4-core container) | speed (CPU) only | delete; the product loses nothing (off) | none needed: its own run refuted it |
| 3 | **Clock lab sources** `raf`, `channel`, `wait` (`view/clock.js:43-85`, C8) | three of the four tick sources; the product uses `timeout` | ≈35 code + part of `clock.test.mjs` (158); 4 sources plus `posted` | `docs/client/evidence/frame-clock-in-a-worker.md`: "Theory and a pre-registered protocol… nothing timed as a result" (T) | cine pacing, speed only | keep `timeout` (and `posted`), move the three to `lab/`; lost: in-product lab arms nothing measured | run the pre-registered protocol once, or move them |
| 4 | **Preset aliases** `fill=0`, `window=v0` (`view/presets.js:15-16`, C7) and **`?view=` refusal** (`viewer/viewer.js:273`, C12) | old lab links mapped to presets; a refusal kept for old links | ≈5 lines + alias tests; two more URL spellings a reader must know | none: "The links of the lab's scripts, kept as aliases" (`presets.js:15`); C7's decision names `?window=v0` and `?fill=0` as the switch spellings | nothing a reader sees | one spelling, `?preset=`; lost: old lab links (C7's decision must move first) | `grep` `lab/` and `scripts/` for the alias spellings |
| 5 | **Progress throttle** `PROGRESS_MS` 100 (`view/view-worker.js:11, 29-40`) | posts fill progress to the page at most every 100 ms | ≈12 code, no direct test; 1 timer; caused a check flake: `docs/reviews/worker-flake.md` "1 in 100… a count that lagged" (M) | no number on file | message volume, speed (T) | post every arrival; lost: nothing measured | interleaved fill, throttle on and off, page main-thread busy time |
| 6 | **Per-ask waiter** `FRAME_TIMEOUT_MS` 15 s (`ts/frame-session.ts:129-145`, `wasm/src/session.rs:23`) | fails an ask whose stream goes quiet 15 s | ≈17 + Rust twin; 1 clause; a defect: first timed from the ask, "4 of 6 frames failed at 15.0 s" (`docs/ARCHITECTURE.md`, dated correction) | after the fix a burst of 6 delivers 6/6 in 31.2 s (M); no number for what it adds over the stall watch (row 21 below), which fires at 3 s when survival is on | dead session (survival off: the wire-only clients, the contract) | rely on the stall watch inside the downloader; lost: a bound for a session used without the downloader | run the slow and cut cells of `dispatch-rig.ts` with the waiter removed |
| 7 | **Keep-ahead** `keepMs` (`downloader.js` ≈350-391, 726-737; `view/controller.js:117-119, 312-316`) | fetches the want past `decodeFirst`, keeps it coded, decodes on approach | ≈75 code + ≈200 test lines (`downloader.test.mjs:1320-1516`); 4 sets/flags; defects `5d0d454cc`, `5081b4630`, `7d83089d3` (PR 468's B1, N1, N3) | `docs/client/evidence/ask-model.md` §12.14-15: **refused as default**; J3 ×0.73 (LTE) and ×0.57 (LOSS) better, J1 ×3.51 and ×4.59 worse (M, two DBT volumes, 4 vCPU, SwiftShader, relay). Reachable only through the "wider" and "whole-series" presets (C7) | data and speed | drop the two presets that use it; lost: J3's gain on far jumps | §14.7 O1/O6 (pre-registered, not run) |
| 8 | **Level delivery** (`?delivery=level`: `downloader.js:74-76, 266-289`; `controller.js:110-113, 175-178, 298-310`; `viewer/pair.js:40-60`; C6) | paints a reduced-resolution prefix first, then the whole frame | ≈80 code + ≈120 tests + `level-check.mjs` 118; 3 deliveries and a fallback; defects `a6512f3a0`, `0daa8d802`, `c50a881d0` (a late level picture evicted or uncounted a whole) | `client/README.md` *Deliveries, timed*: first picture `dbts_b1` CLEAN 469 → 279 ms (×0.59), LTE ×0.92; the fill ×1.58 to ×5.18 slower (M, one 4-core host, software GPU, relay) | speed only; decided switchable for testing (C6) | the `view` delivery alone; lost: ~190 ms to the first picture on a clean link, against a fill up to 5× slower | already measured; what is owed is the owner's trade, on a phone link |
| 9 | **`readMin`** BYOB reader (`ts/frame-session.ts:195-210, 340-398`, off) | reads a frame whole into one buffer | ≈70 code; 2 clauses; defect `4019518ad`, lost at `dd681539d`, restored `f157a8c23` | `docs/CLIENTS.md` §Reading a frame whole: downloader CPU −97 ms and renderer peak −38 MB a fill, the fill ties (M); cost: a session slower than 44 kbit/s is re-dialled (`CLIENTS.md:408`) | speed, memory; off, so it earns nothing shipped | delete, or turn it on: an owner's trade either way (`CLIENTS.md:410`) | none: the trade is on file; a phone fill would move it |
| 10 | **`recycleAtBytes`** (`downloader.js:264, 625-636`, off; C10) | replaces a session before a byte budget | ≈15 code; 2 clauses; none found | `docs/ARCHITECTURE.md` §Recycling: emulated stall +22 500 → +2 120 ms at 40 ms (M, lab relay, 20 Mbit, 61 MB); costs +8.5 % of a healthy fill (`:1761`); the WebKit bug it mitigates **not reproduced** | dead session on iOS (T) | **decided** kept (C10) | one iPhone 61 MB fill, on and off |
| 11 | **Two queues and `promote`** (`downloader.js:67, 111-119`) | asked frames dispatch before fill frames; a queued asked frame moves up | ≈12 code; 2 dispatch-rig clauses; none found | no number on file for the split | speed (ask latency during a fill) | one FIFO | ask latency in a decode-bound fill, one queue vs two, interleaved |
| 12 | **`askDepth` 4** (`downloader.js:26`, the want's asks) | up to 4 single-frame asks instead of one run | ≈60 code shared with the run logic; ≈150 test lines; defects `49228e16a`, `0d50cafd5` (in the run logic around it) | `docs/adr/client-window-depth.md`: D_min 2–5 (M, netem, 10 Mbit, 6/6 within ±1 of theory); **the 4 itself: no number on file** | speed | a fixed depth from the measured D_min | depth 2, 4, 6 interleaved on the netem cells already on file |
| 13 | **Memory window** 256 MiB (`view/controller.js:7, 75-81`; `store.js:61-66, 124-129`) | holds decoded frames up to 256 MiB, evicts farthest first | ≈25 code + ≈60 tests; 1 budget; none found | `docs/client/evidence/what-a-view-asks-for.md` *M*: **Assumed** ("Assumed, for the owner… 256 MiB"); no measurement of what it protects | a tab killed for memory on a phone (T) | a fixed frame count; lost: scaling with frame size | a phone's tab-kill threshold at 256, 512, 1024 MiB on one DBT volume |
| 14 | **Coded-frame cache** (`transport/cache.js`, OPFS file per frame, XXH3, identity manifest, 256 MiB memory fallback; `downloader.js` `fromCache`/`read`/`keep`/`toCache`/`serveKept`) | keeps coded frames across opens | ≈180 + ≈35 (`serveKept` bound) code; `cache.test.mjs` 162 + ≈480 downloader test lines; defects `5081b4630` (a drop racing a write, PR 468), `3071ee068` (the read bound left decoders idle, fill 7–22 % slower) | `docs/client/evidence/cache-plan.md` §11.2: 10 of 96 starts refetched (M); §11.15 writes after quiet ×1.06 of the fill (M); `ask-model.md:901`: a frame read from the cache "slower by ~150–200 ms on LTE (measured, not diagnosed)"; §11.16 read bound: 2 003 → 763 ms at 10 decodes/s on a node stand-in, no gain at 21/s, phone unmeasured | network bytes on a reopen; speed only where the wire binds (D) | `cache: false`; lost: a reopen's bytes (the whole series, 23.2 MB for `dbts_b1-q8-g8` view, `ask-model.md:529`) | a reopen and a revisit on a phone link, cache on and off, interleaved |
| 15 | **Dispatch-rig clauses that `downloader.test.mjs` also holds** (`contract/dispatch-rig.ts`, 2135 lines) | seven survival and group claims checked twice: crashed decoder, hung decode, lost twice, failed redial, redials run out, a dial that never settles, an ask mid-group | the rig is the largest client file; it runs in the browser steps of the gate (`scripts/gate.sh:198`); rig defects `8df99c81e`, `0e433c8bc`, `3333667ff` and a four-page flake (`docs/CLIENTS.md`) | caught product defects `b9dab96ec`, `31e42be9b`, `7ecf830de`/`b84497b39` (by message) — but no message says which of the seven pairs caught something the other missed | correctness (a test, not a mechanism) | keep the clauses that need a real worker and decoder in the rig, the rest in `downloader.test.mjs`; lost: the second check | for each pair, mutate `downloader.js` and see whether one or both fail |

## The rest, one line each

**Pays, with proof on file** (judged by the failure it stops where it guards one):
* Stall watch by bytes, `stallMs` 3 s (`downloader.js:593-603`): a cut noticed in 3 016 ms vs 5 006 by probe; 7/7 fills on a 700 kbit link vs 0/7 (M, `ARCHITECTURE.md` §Detection by the bytes, headless Chromium, `link_impair`).
* Resume and re-dial, `tries` 5, epoch fence (`:619-659, 843-884`): 0 frames failed vs 476 without it, at ~180 ms a resume (M, 428 KB frames, 20 Mbit, 7 rounds); defects `f136363f1`, `f77a57eda`, `0a2d2bd86`.
* Dial deadline 5 s doubling to 120 s: a held server fails at 29.1 s vs >180 s pending; a fixed 5 s never reconnects under Chromium's throttle (18.5 s) (M, Chromium 141, loopback); defect `b367e5619`. The 5 s is *derived* ("two lost handshake flights").
* Decode deadline 10 s plus `frozenMs` (`:674-683`): hangs fail by name (M, fault bench); a phone load lost 3 groups before (`docs/reviews/hidden-page-decode.md`, one load); defect `6c5ad79e3`.
* Decoder replace and `ATTEMPTS` 2: three silent losses closed (FRAMELOSS, M); the re-dispatch from `copies` itself has no number.
* Forget only on the page's ack: a tie in time (×0.985 Chromium, ×1.022 Firefox 157, M) and it stops a delivered frame being failed (`471d54f9b`).
* Holding the decoder's port (1 line): 2 of 17 Firefox fills lost a frame before, 0 of 14 after (M, Firefox 157).
* Ended runs kept owed (`forgetEnded`): 13 of 30 visits failed before, 0 of 30 after (M, `docs/adr/stream-shape.md:461`).
* Whole AV1 groups (`wholeGroups` and kin): correctness by `docs/av1/adr-unit.md` §3; the defects `49228e16a`, `0d50cafd5` were in it, not caused by having it.
* Transport file re-read before a re-dial: "could not be re-dialled" before, `received 2, exact 2` after (M, one run each).
* `requestOnce`, envelope checks (`MAX_FRAME_LEN` 64 MiB, truncation): correctness, no number needed.
* Opening ask in the URL: −1.13 RTT to the first frame, −1.52 at 4× (M, `ARCHITECTURE.md` §The opening ask).
* Fill re-issued on the asked frame's head: fill −34 to −256 ms at 10 % loss, asks tie (M, relay, Chromium 141, nothing past 103 Mbit).
* Decoder count `min(3, cores)`: 1 508 / 899 / 723 ms with 1/2/3 decoders on 4 cores; no gain from a third on 2 (M, `ARCHITECTURE.md:1262-1263`, pinned cores).
* Dispatch lookahead `perDecoder` 2: batch 221 vs 276 ms against round-robin on short mixed queues, a wash on long ones (M, `docs/decode/README.md:333-338`, decode bench).
* Wire buffer ring (C14): −19.2 MB peak on 87 × 512² 16-bit, −3.2 MB at 30 frames (M, `docs/decode/README.md`); `contract/ring.ts` holds it.
* View worker: an ask inside a 200 ms long task on screen 132–169 ms sooner; cine 0 % late vs 20–21.5 % (M, `docs/client/evidence/view-worker-under-a-busy-page.md`, 4-vCPU container, software rasteriser).
* Dialling link (C13): 0.97 RTT to frame 0's last byte (M, `open-dial-first.md` §4, synthetic 24-frame study, netem 40/80/160 ms); its check refuses a wrong series.
* List preload: ~3 RTT to frame 0 on a first visit, 0.4 MB a visit (M, `list-preload.md`, synthetic study); a hand-kept file list can go stale (T).
* Want order 3 ahead : 1 behind: up to 8 % less wait back, 10–15 % fewer bytes at G 1 (M, `ask-model.md` §15, one DBT volume, emulated LTE); one leg past its rule by 0.3 %.
* Lost vs refused, re-want after `RETRY_MS`: 0 of 50 withheld where the parent withheld 40 (M, `a-frame-lost-in-an-outage.md`, one run); the 1 000 ms value has no number.
* Withholding a failed exactness check, the pair check, the 10-bit depth-cut guard, the cache identity key: correctness rules; judged by the wrong picture each stops, no speed number needed.
* Paint coalescing (one in flight, one waiting): the latest frame wins; no number, correctness (T for speed).
* Worker death and start-failure handling in `view.js`: a dead view said loudly, not hung (`221e3deb7`).
* The contract's shared clauses, fakes and browser runners: on file as catching eight WASM failures by name (`6ea9f10de`) and three more product defects; the only check of the WASM and WS clients.
* `run_wire.sh` pages: the only client check against the real server's semantics.

**Decided by the owner, earnings noted, not proposed against:** the WASM client (C1; ≈890 lines, 110 KB vs 4.1 KB gzipped, "two readings found what one missed", no number); the WebSocket client (C1, S3: a UDP-swallowing path costs 4 004 ms, M); presets (C7: on-demand ×0.38–0.65 of the data on J cells, M); `recycleAtBytes` (C10, row 10).

**No number on file, small:** telemetry (≈230 lines, four defects `ab8bf235a`, `7d77ddacf`, `dca69f146`, `c8de3650a`; its cost a tie within ±40 ms, M; its benefit is field data, an instrument — TELEMETRY-INTO-PRODUCT owns it); the window strip `?strip=1` (≈120 lines, defect `691cfcdb8`) and the overlay `?overlay=1` (≈15), debug views a reader never asks for; touch gestures (103 lines + 555 test lines, three defects) and the phone's tap mode (four layout defects), "built, not tried on a phone" (`docs/client/design.md`) — the only test of either is a phone sitting with readers; full screen (18 lines, headless only); `?series=` and the list (required for more than one series; the id regex refuses path tricks); `CLOSE_DEADLINE_MS` 1 s in `consumer.js` (a downloader that never answers is ended anyway; one clause).

## Found in passing

* **A stale line in the docs:** `docs/ARCHITECTURE.md:1812-1813` says "Not built: `dialMs` in the WASM client", but `client/transport/wasm/src/session.rs:32, 448` read `dial_ms` (added `3fa735cb8`, 2026-10-16). Not edited here (§The skeptic's brief: no edits).
* **Contract suite run times** are printed per step by the gate but recorded nowhere on file; the only figures are whole-gate times (588, 359, 236 s). A row weighing the rig's cost needs one gate log with the steps' times.

## Fixtures and limits

Read from code and docs at `aa8e4958e`; nothing run. Every benefit above is the source's, under the source's condition:
4-core cloud containers, headless Chromium 141 to 158 (Firefox 157 where named), software decode or SwiftShader, netem or
a userspace relay, loopback where named, DBT volumes (`dbts_b1` and others named in each source) or synthetic studies; no
radio, no phone, except the one phone load of `hidden-page-decode.md`. Line counts are read, ±20 %. Defects are what commit
messages and dated doc corrections say; history re-imported by merges hides older ones. Where the link binds and where the
decode binds is not decided by any row here: the speed rows (7, 8, 11, 12, 14) say only what their sources measured.

**How it serves the value statement:** each row says whether a mechanism the reader pays for (in code read, states to keep
true, defects) gives the reader a faster, safer or more complete picture on a phone link, so the owner can keep what earns
and drop what does not.

## For the owner, in plain words

Most of the client's machinery pays for itself, and the proof is on file: the parts that notice a dead connection,
reconnect, replace a stuck decoder and refuse a wrong or unverified picture each stop a failure that was seen before they
existed. What does not yet earn its place is a short list. Three pieces are switched off or unreachable and could go
without any reader noticing: the QUIC-versus-WebSocket race (nothing in the product can select it), the decoder
start-on-need flag (its own measurement failed it), and three lab clock sources in the cine code. A few small
conveniences carry old spellings or timers with no evidence (the preset aliases, the 100 ms progress throttle, the 15 s
per-ask timer that the 3 s stall watch mostly covers). The larger items — keep-ahead, the level delivery, the coded-frame
cache, the 256 MiB memory budget and the ask depth of 4 — each cost real code and past bugs, and each was measured only in
a container, never on a phone; for each, the table names the one experiment that would settle it. Nothing here decides
anything: what counts as "significant" is yours, and COMPLEXITY-DEFENCE argues the other side next.
