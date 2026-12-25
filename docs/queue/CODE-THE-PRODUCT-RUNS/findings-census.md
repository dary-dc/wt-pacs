# Findings that said "remove" or "move to `lab/`": what became of each

*Read 2026-12-25. Status checked by `git grep` over `server/src`, `client/`, `common/`, `deploy/`, `ingest/`, `carrier/`,
`scripts/`, `.github/` at this checkout's HEAD `887542341` (`claude/code-the-product-runs` = `claude/release-v0` `2b7610d05` +
`claude/leftovers-census` `f012a120e`). Nothing was run. Days run from the date the item was found to 2026-12-25 while it is still
present, or to the removal's commit date once it was removed.*

**Sources read.**

* `docs/paths-inventory.md` (2026-12-21, read at `aa8e4958e`; this checkout), rows C1–C16, S1–S13, D1–D13, §Proposals, §Groups, §Product and lab (B1–B16).
* `docs/surface-census.md` and `docs/surface-census/*.md` (2026-12-22, corrected 12-23; this checkout).
* `docs/lab-only-in-the-product.md` (2026-12-25, at `2b7610d05`; `claude/leftovers-census` `f012a120e`, draft PR 851).
* `docs/app/decision.md` §7 "What native removes, and when" (2026-12-24; `claude/native-transport-decision` `15ffc0496`, PR 823).
* Ledger `claude/work-ledger` `4bc43336b`: `docs/queue/COMPLEXITY-SUMMARY/page.md` (12-22, twelve candidates), the
  `COMPLEXITY-*`, `CLEAN-*`, `UNIFIED-CLEAN*`, `UNUSED-CODE-OUT*`, `AV1-UNUSED-OUT*`, `*SIMPLIFY*` row files and findings,
  `docs/queue-measure-2026-12-22.md` (§The removals brief, SIMPLIFY-NOW), `docs/lines/coordination.md`, `docs/queue/TO-DECIDE-12-24.md`.
* `docs/proposals/simplify-fable.md` §6 on `claude/simplify-audit-1130` `03f9cf32d` (SIMPLIFY-AUDIT, 2026-11-30).
* PR 794 (open, into `claude/release-gather-5`): `docs/proposals/next-simplifications.md` on `claude/simplify-search-1224` `90f00f177` (2026-12-24).
* PR states from the GitHub API: 637, 639, 643, 677 merged 12-23; 811 merged 12-24; 757, 794, 805, 823, 851 open.

**Verdict labels.** *remove*, *move to lab* (includes "behind `lab-levers`"), *measure first* (a run decides, the loser goes),
*owner's* (put to the owner with no recommendation). **Status labels.** **removed**; **present: nobody** (no fix row, no owner
question found); **present: owner** (a built PR or a held row waits for the owner's yes or merge); **present: run** (waits on a
named run or event); **refused** (the owner's word to keep); **reversed** (a later source turned the verdict to keep).

## The table

| # | item (code) | sources (section, date found) | verdict given (quoted) | status at HEAD | days |
| --- | --- | --- | --- | --- | --- |
| 1 | the QUIC-or-WebSocket race, `client/transport/ts/race-session.ts` | OPT-SIMPLIFY S6 (11-11): ws/race "unreachable from any product page"; SIMPLIFY-AUDIT C7 (11-30); paths-inventory C2 (12-21, "keep"); COMPLEXITY-SUMMARY item 8 (12-22) | owner's: "remove it, or wire an automatic fallback" | **removed** `baf90804f` 12-22 (the owner, 12-22: "the WebSocket fallback replaces the race") | 41 |
| 2 | cine clock sources `raf`, `channel`, `wait` (`client/view/clock.js`) | paths-inventory C8 (12-21); COMPLEXITY-SUMMARY item 3 (12-22) | remove: "the four unused clock sources: remove" | **removed**: moved to `lab/frame-clock/sources.js` `30f625017` 12-22, deleted there (`b1c7a996f`) | 1 |
| 3 | `posted` clock source, `View.tick` (and `View`'s lab calls `valueAt`, `ledger`, `cine`, `repaint`) | `docs/design/api-v0.md` D2 (12-06: "V1, keep, minus `tick`"); paths-inventory C8 (12-21); surface-census §Already in flight (12-22); lab-only §2 (12-25, cited) | remove (`tick`, `posted`); one lab door for the rest | **present: owner** — `clock.js:13,21`, `view.js:176`, `view-worker.js:120`; "waits for the owner's V1 or V2" (surface-census) | 19 |
| 4 | `pixels: "shared"` (`frame-buffer.js`, `decoder.js`, `LAB_KEYS`) | paths-inventory C9 (12-21); PR 794 table (12-24); lab-only §1 (12-25) | measure first: "otherwise the shared path is removed"; lab-only: "keep until that run, then remove by its rule" | **present: run** — the phone sitting's cell M, pre-registered, not run | 4 |
| 5 | `startOnNeed`, `readMin` (downloader, sessions) | `claude/delete-lab-hooks` `b8e35c57b` (12-06); paths-inventory C10 (12-21) | remove: "`startOnNeed` and `readMin`: remove" | **reversed**: lab-only §2 (12-25): "keep while those harnesses pass it" / "keep (a contract clause is its user)"; present in `consumer.js` `LAB_KEYS` | 19 |
| 6 | the byte-budget recycle: `recycleAtBytes` trigger, `--stall-after-bytes`, clauses `aSessionNearItsBudgetIsReplaced`, `aRecycledSessionTakesTheOwedAsk` | decision.md §7 (12-24); SIMPLIFY-NOW step 1 | remove "**now** with the recycle" | **present: owner** — SIMPLIFY-NOW "**held**: the owner's yes to the removals". Note the owner's earlier keep: "(2) `recycleAtBytes` kept" (12-09), and COMPLEXITY-SUMMARY item 3 kept "the server's stall arm in the lab build" | 1 |
| 7 | `--opening-ask` server flag | SIMPLIFY-AUDIT C4 (11-30, the client's `openingAsk: false`, gone since); paths-inventory S5 (12-21); decision.md §7 (12-24); SIMPLIFY-NOW step 2 | remove: "`--opening-ask`: remove the flag" | **present: owner** (`main.rs`, `server.rs`); SIMPLIFY-NOW held | 4 |
| 8 | `--hold-sessions` (lab-levers) | paths-inventory S6 (12-21); lab-only §2 (12-25); SIMPLIFY-NOW step 4 | remove: "the three unused levers: remove" | **present: owner**; SIMPLIFY-NOW held. **Sources disagree**: decision.md §7 says "`--hold-sessions` and the rig kept: the page dials on every carrier" | 4 |
| 9 | `--fill-resumes-after-asks` (lab-levers) | paths-inventory S6 (12-21); lab-only §2 (12-25); SIMPLIFY-NOW step 4 | remove ("**nobody**" runs it) | **present: owner** (`lab_levers.rs`, `planner.rs`); SIMPLIFY-NOW held | 4 |
| 10 | `--reply-repeated-initial` and its quinn-proto patch | paths-inventory S6, B6 (12-21); COMPLEXITY-SUMMARY item 7 (12-22) | remove: "Drop the patch; its evidence stays in `docs/`" | **removed** `e2c05eff3` 12-22 (the owner, 12-22) | 1 |
| 11 | `--advise-tile-names` (lab-levers) and `tile_advice_ab.py` | lab-only §2 (12-25); SIMPLIFY-NOW step 4 | remove: "**remove** with its script" | **present: owner**; SIMPLIFY-NOW held (its field moved behind `lab-levers` by row 12) | 0 |
| 12 | lab arms compiled into the server: the planner's `served` set, the link's stall and cwnd window, tile-name advice, the two-frame fill window | paths-inventory B5 (12-21, "leave"); COMPLEXITY-SUMMARY item 3 (12-22) | move to lab: "Move them behind `lab-levers` or into `lab/`" | **removed** (behind `lab-levers`): PR 637, merged 12-23 | 1 |
| 13 | paint `settle` and its ~230 check lines, `painter.js` and `settle.js` in the product image | COMPLEXITY-SUMMARY item 3 (12-22) | move to lab | **removed**: to `lab/paint-settle/`, out of the image, PR 637 merged 12-23 (`painter.js` stays in `client/paint/` for the paint check only, not shipped) | 1 |
| 14 | the JS range pass, the 100 ms progress throttle, the deferred GL start | COMPLEXITY-SUMMARY item 3 (12-22) | move to lab | **present: nobody** — LAB-OUT-OF-PRODUCT left them: "product timing; this brief forbids behaviour changes"; no later row | 3 |
| 15 | `bbr-bound` controller (`loss_bound.rs`) | paths-inventory S2 (12-21: "`bbr-bound` alone has no user"); COMPLEXITY-SUMMARY item 6 (12-22) | remove: "Delete the loss-bounded BBR now" | **present: owner** — coordination.md 12-22: "Asked, not answered: … `bbr-bound` or a fixed pacer as default … (the owner leans yes)"; now reworked (BBR-START-UNDER-BOUND-FIX on `claude/bbr-bound-first-round`) | 4 |
| 16 | `cubic-restart` controller (`restart.rs`) | paths-inventory S2 (12-21); COMPLEXITY-SUMMARY item 6 (12-22); PR 794 table (12-24) | measure first: "the loser goes" | **present: run** — one phone Wi-Fi rerun, `bbr` against it (T1); not scheduled | 4 |
| 17 | feature `lab-classify`, `Congestion::CubicClassify`, `lab/cc-classify` as a root workspace member | paths-inventory B2 (12-21) | remove: "**cut** the link: drop the feature, the dependency and `Congestion::CubicClassify`" | **present: nobody** (`server/Cargo.toml`, `main.rs`, `Cargo.toml:18`, `Containerfile:27–28`) | 4 |
| 18 | the gate's `git apply --check` of `lab/disk-access-bench/arms/*.patch` | paths-inventory B7 (12-21) | remove: "**cut** the gate step" | **present: nobody** (`scripts/gate.sh:363`) | 4 |
| 19 | `deploy/Containerfile.prebuilt` | paths-inventory D1 (12-21); `design/deploy-from-zero.md` (12-23, cited by PR 794) | remove: "`Containerfile.prebuilt`: remove" | **present: nobody** — §Groups item 2 names an owner question ("whether any workstation … still uses D1"), not found on TO-DECIDE-12-24 or as a row | 4 |
| 20 | `deploy/build-arm64.sh` | paths-inventory D2 (12-21); deploy-from-zero (12-23) | remove: "Nothing runs it" | **present: nobody** | 4 |
| 21 | the `<commit>-stats` image tag (`image.yml`) | paths-inventory D12 (12-21) | remove: "the `-stats` tag: remove" | **present: nobody** | 4 |
| 22 | `VIEWS` (`deploy/web-files.sh`, `Containerfile`, `compose.yml`) | paths-inventory D6 (12-21) | remove the variable: "merge into one" | **present: nobody** — §Groups item 3: "*Owner:* nothing beyond the proposals" | 4 |
| 23 | `?view=` refusal; the `?fill=0`, `?window=v0` aliases of `?preset=` | DK-SIMPLIFY (12-11, "the aliases after TERMS-DK's renames"); paths-inventory C12 (12-21, "keep the refusal"); surface-census U1 (12-22) | remove (U1) | **removed** `2dbaf9fd7` 12-22: aliases refused by name, `?view=` no longer refused (the presets themselves stay, as the owner's 12-09 keep asks) | 11 |
| 24 | page messages: `byteCount`, `decoded`, `closed.reason`; early-dial `connect` fields; `perDecoder`/`askDepth` as product keys; `resumed`/`recycled` kinds; the paint worker's own `onmessage` | surface-census P1–P3, P5, P6 (12-22) | remove ("what goes") | **removed** 12-22: `20fbc292d`, `f99f8b6f6`, `bd9b58a61`, `43e76530c`, `05a3b0edc`. P4 (per-route exact tally) **reversed** in the census's own review: "Stays unless the lab counts the split itself" | 0 |
| 25 | wire: `end_session`, `?ask=frame:N` in the server, `stream_frames` with an end omitted, TS `decodeFodMsg`, dev-server `/harness` | surface-census W1–W4 (12-22) | remove | **removed** `622a622aa` 12-22 (`decodeFodMsg` moved into the contract's fake) | 0 |
| 26 | `stats().inFlight` on the TS and WASM sessions | surface-census W4 and `surface-census/wire.md` C9 (12-22) | remove: "Drop `inFlight` from the session's stats" | **present: nobody** (`frame-session.ts:290`); WIRE-ASKS-TRIM did not take it | 3 |
| 27 | `--initial-rtt-ms`, `--send-window-bytes` into `lab-levers`; `series-probe --timeout-ms`; carrier `--cert`/`--key` names | surface-census S1, S2 (12-22) | move to lab (S1); remove/rename (S2) | **removed** `342464968` 12-22 and the rest of SERVER-FLAGS-TRIM | 0 |
| 28 | `end_stream` / `endStream()` | surface-census §Held (12-22); decision.md §7 (12-24) | remove when the wake before *Lossless* "is run or dropped"; §7: "**not now**" | **present: run** — the wake's phone run, owed | 3 |
| 29 | `frame:N` in `lab/loopback-relay`'s opening-ask reader (and the address's `fill:A-B` read twice) | RELAY-OPENING-ASK-FILL-ONLY (12-23); decision.md §7 (12-24); SIMPLIFY-NOW step 3 | remove: "the relay's reader and `frame:N` go **now**" | **present: owner** — fix built, PR 757 open (into `claude/release-wire-asks-trim`); relay test still asserts `request_frame` (`main.rs:262`) | 2 |
| 30 | dav1d's thread count option `d.threads ?? 1` (`av1-dav1d.js:16`) | lab-only §1 (12-25); SIMPLIFY-NOW step 5 | remove: "product: `1`, the option gone (**remove**)" | **present: owner**; SIMPLIFY-NOW held | 0 |
| 31 | `mainScriptUrlOrBlob` (`av1-dav1d.js:15`, `htj2k.js:37–38`, `flip-glue.js:8`) | lab-only §1 (12-25); SIMPLIFY-NOW step 5 | move to lab: "**move to `lab/`**: the product drops it" | **present: owner**; SIMPLIFY-NOW held | 0 |
| 32 | cross-origin isolation headers (`wt-pacs.conf.template:28–29`) and the client's isolation guard | paths-inventory X1 (12-21, "scope the guard"); `client/evidence/isolation-need.md` §3 (12-22); lab-only §1 (12-25) | owner's: "whether the deploy keeps the three headers"; lab-only adds "one reason against keeping them" | guard **removed** `ad333f40f` 12-22; headers **present: owner** ("already asked") | 3 |
| 33 | the WASM browser client (`client/transport/wasm`, ~870 lines) | decision.md §7 (12-24): "a candidate on its own, the owner's" | owner's | **refused**: "We want two product clients" (the owner, 2026-12-11, confirming 2026-10-16; paths-inventory C1) | — |
| 34 | dav1d build variants and tooling to `lab/` (`dav1d/build.sh`, `simd-mt`) | `CLIENTS.md` §Proposed: the WASM client and the dav1d tooling to `lab/` (before 2026-10-16; date not verified) | move to lab | **refused**: "including decoders and build tools, is considered another product path. We keep them" (the owner, 2026-10-16) | — |
| 35 | the paused native client off `main` (`client/native`) | SIMPLIFY-AUDIT R4 (11-30): "leaves `main` until it resumes" | remove | **refused** (already, 11-15): "we are pausing the native path. we will merge it, and in the future keep experimenting with it" | — |
| 36 | `--raw-quic` flag | decision.md §7 (12-24) | remove "at native: on always, the flag gone" | **present: run** (an event: native ships); the owner's standing word: "the native protocol off by default" (12-09) | 1 |
| 37 | the second ingest (Rust copy, stand-in parser, equality harness) | COMPLEXITY-SUMMARY item 1 (12-22) | remove: "the other leaves the product tree (to `lab/` or a branch)" | **refused for now**: "the **Rust** ingest is to be the product's one, later (item 1: nothing removed now, ingest is not a priority)" (the owner, 12-22) | — |
| 38 | the io_uring reader and its deployment surface (seccomp profile, limits, SELinux draft) | COMPLEXITY-SUMMARY item 2 (12-22) | measure first: "a tie deletes the ring and its deployment surface" | **present: run** — P0 on the deploy target; the owner, 12-22: "more data on the disk readers across machines" | 3 |
| 39 | AV1 4:2:0 grey and the spatial-layer walk | COMPLEXITY-SUMMARY item 4 (12-22) | remove: "go now (no ingest writes them)" | **removed** `8860d980f` 12-22 (PR 643) | 0 |
| 40 | `av1_next`, `av1_layer` exports in `dav1d_wrap.c` | AV1-UNUSED-OUT result (12-22) | remove: "They go with the next decoder rebuild" | **present: nobody** (no rebuild queued) | 3 |
| 41 | the lossless AV1 route (ingest options, split payload, colour transforms, 12-bit decode) | COMPLEXITY-SUMMARY item 4 (12-22) | move to lab (owner 12-22: "its code goes to the lab") | **removed** `b34edb8d1` 12-22 (to `lab/av1/tools/lossless.py`; refused by name in the clients) | 0 |
| 42 | lab and native steps in every gate run; the nightly timing job's schedule | COMPLEXITY-SUMMARY item 5 (12-22) | move: "Lab steps to their own non-blocking job"; "the nightly job's schedule removed" | **removed** `7a28408f5` 12-22 | 0 |
| 43 | four parallel tile reads a session (tile slots) | COMPLEXITY-SUMMARY item 9 (12-22) | measure first: "A tie keeps one slot" | **present: run** (one container run; not scheduled) | 3 |
| 44 | no producer or no caller: receiver `update` kind and revisions, `Downstream` hook, WAL, carrier DELETE and one-shot POST, sender `transport` key, server digest pairing; also `check-fastpath`, one store a series | COMPLEXITY-SUMMARY item 12 (12-22) | remove: "Refuse by name what has no producer; drop the rest" | **removed**: PR 639 merged 12-23. **Reversed** for two: `check-fastpath` ("three lab scripts run it") and one store a series kept | 1 |
| 45 | per-frame lab stamps `stamps.mediaReads` and `boot` in the downloader | PR 794 item 1 (12-24) | move out: "per-frame lab stamps out of the product" | **present: owner** — built, PR 805 open; TO-DECIDE-12-24 D1: "two more are ready on 816's tree: PR 805 …" | 1 |
| 46 | the cine's per-paint log, kept always | PR 794 item 2 (12-24) | remove unless the lab asks | **removed** `91e92d34c` 12-24 (`log = null` by default) | 0 |
| 47 | the deploy's `exact` service, `pair` profile, `EXACT_*` | PR 794 item 3 (12-24) | remove: "no pair route at all" | **removed** PR 811 merged 12-24 | 0 |
| 48 | the `ws_user_timeout_ms=` banner line; the second TLS parse and bind fallback | PR 794 item 5 (12-24) | remove | **removed** `9fb71d88b` 12-24 | 0 |
| 49 | lab and check hooks in `viewer.js`; check modules in the web image; `onePass`, `reuseCopyBuffer`; three lab flags in the default server | CLEAN-FIND (11-11); FABLE-SIMPLIFY P3, P11 (11-11) | move to lab / remove | **removed** 11-11 (CLEAN-PRODUCT, PR 371: `1ab25a58`, `c2034cb3`, `f866da46`) | 0 |
| 50 | the AV1 deep route and mixed route, the scalable layer's preview | FABLE-SIMPLIFY P10 (11-11); SIMPLIFY-AUDIT C5 (11-30) | remove: "the AV1 paths nothing reaches … leave" | **removed** (absent at HEAD; commit not traced). **Reversed** for `refuseWebCodecs`: kept, "the gate's only browser check of dav1d" (lab-only §2) | not verified |
| 51 | ask-order settings `waitAhead`, `span`, `holdEveryOther` | SIMPLIFY-AUDIT C3 (11-30) | remove | **removed** `3d9e25c4e` 12-01 | 1 |
| 52 | the carrier's experimental HTTP/3 listener (`carrier/src/quic.rs`, feature `quic`) | SIMPLIFY-AUDIT R5 (11-30) | remove | **removed** (absent at HEAD; commit not traced) | not verified |
| 53 | `copyBuffer: "kept"`, `pack: "loop"`, the WebSocket's `refused` flag, schema-1 visit reports in `dev-server.py` | V0-SIMPLIFY-SEARCH-CLIENT/-SERVER (12-07, 12-08) | remove | **removed** 12-09 (`f0e2a7e07`, `5b6d4c90b`, `aacc0f1be`, `bbc9f0071`; merged `a7a6e2d02`) | 1–2 |
| 54 | lab crates in the product's workspace and image build (`lab/noise-ingest`, `lab/http3-get`, `lab/cc-classify`, `frame_cache.rs`) | CLEAN-PRODUCT item 16 (11-11); paths-inventory B3, B4 (12-21); PR 794 table (12-24) | move out of the product's build: CLEAN-PRODUCT "item 16 workspace split, yes/no"; B3/B4 propose moving two of them *into* the product instead | **present: owner** (`Cargo.toml:18–21`, `Containerfile:27–34`); no answer found | 44 |

Left out on purpose: items whose verdict was *keep* or *kept by function* (C1, C3, C5–C7, C11, C13, C14, C16, S1, S3, S7–S13,
D3–D5, D7–D11, D13, B5, B8–B10, B14, B16); moves *into* the product (B3, B4, B11's `stale-port.mjs`, B12, B13), and
COMPLEXITY-SUMMARY items 10 and 11, whose verdicts are a measurement and a change, not a removal; lab-only removals inside
`lab/` (CLEAN-PRODUCT item 11, the frame-clock protocol); `docs/` records (SIMPLIFY-AUDIT R3, R6).

## SIMPLIFY-NOW (`docs/queue-measure-2026-12-22.md` on the ledger, lines 67–68 and §SIMPLIFY-NOW at 7504)

The row exists: "SIMPLIFY-NOW (**held**: the owner's yes to the removals; appended by SIMPLIFY-AT-NATIVE, 12-24, step 4 by
LEFTOVERS-CENSUS, 12-25 …)", due 12-31, after SIMPLIFY-AT-NATIVE-FIX-REVIEW. Its review row SIMPLIFY-NOW-REVIEW is held too.
Files it names:

* step 1: `client/transport/downloader.js:280`, `consumer.js`, `lab/session-survival/page.js`, `recycle_cells.sh`,
  `client/contract/dispatch-rig.ts:1653,1917`, `downloader.test.mjs`, `server/src/transport/server.rs:2315–2325`,
  `server/src/main.rs:135,162,170`, `server/scripts/check_telemetry_absent.sh:42–44`, `server/Cargo.toml`,
  `lab/disk-access-bench/arms/*.patch`, `server/README.md:151`, `docs/ARCHITECTURE.md`;
* step 2: `server.rs:626,844`, `main.rs:98–99`, `lab/page-open/run.mjs:209`, `lab/scripts/first_ask_cells.sh`,
  `lab/window-harness/src/bin/first_ask.rs:33`;
* step 3: `common/fod`, `wire.ts`, the server's and `lab/loopback-relay`'s readers, `cold_fill.rs:110`, `first_ask.rs:162`,
  `client/transport/ts/test/stub.ts:40`;
* step 4: `server/src/transport/lab_levers.rs`, `read_path.rs`, `link.rs`, `main.rs:137,164`, `server/README.md:153`,
  `lab/disk-access-bench/tile_advice_ab.py`, the two `arms/*.patch`;
* step 5: `client/decode/av1-dav1d.js:15–16`, `htj2k.js:37–38`, `lab/av1/delivery/total-time/run.mjs:103`,
  `top-first/run.mjs:104`, `client/contract/flip-glue.js:8`.

**It already covers** rows 6, 7, 8, 9, 11, 29 (also built separately as PR 757), 30 and 31. It leaves out on purpose row 4
(`pixels: "shared"`) and row 28 (`end_stream`). **It does not cover** the items present with nobody on them (14, 17–22, 26, 40),
nor rows 3, 15, 32, 45, 54.

## Totals

* **Found: 54** items (deduped; 20 of them in more than one source).
* **Removed or moved: 21** (rows 1, 2, 10, 12, 13, 23–25, 27, 39, 41, 42, 44, 46–53). Two of them (50, 52) have no commit traced.
* **Present, nobody asked: 9** (14, 17–22, 26, 40).
* **Present, waiting on the owner: 13** (3, 6–9, 11, 15, 29–32, 45, 54); 8 of them sit in the held SIMPLIFY-NOW row.
* **Present, waiting on a run or an event: 6** (4, 16, 28, 36, 38, 43).
* **Refused or deferred by the owner: 4** (33, 34, 35, 37).
* **Reversed to keep by a later source: 1 whole item** (5), and in part rows 24 (P4), 44 (`check-fastpath`, one store a series), 50 (`refuseWebCodecs`).
* **Median days waited**, the 29 items still present that the owner has not refused: **4 days** (range 0–44; the outliers are
  row 54 at 44 days, rows 3 and 5 at 19). Removed items with a traced date: median **0 days** from found to removed (range 0–41).

## Why items waited, as the sources show it

* The inventories were barred from removing: "Nothing is removed or decided here … The owner settles each" (paths-inventory),
  "Nothing is removed here: each candidate below has its own row" (surface-census), "nothing run, nothing removed. Each verdict
  is a recommendation for the owner" (lab-only). A finding moved only once a row or the owner picked it up.
* Once the owner said yes, removal took a day: the 12-22 decisions on COMPLEXITY-SUMMARY items 3, 4, 5, 7, 8 and 12, and the
  census's fix rows account for 13 of the 21 removals, all built by 12-23. PR 794's three removals (rows 46–48) took 0 days.
* decision.md §7 groups its *now* list as "Each is a removal, so each waits for the owner's yes", and SIMPLIFY-NOW is held on
  that one yes. TO-DECIDE-12-24 (D1–D10) does not ask for it (checked by grep: no SIMPLIFY-NOW, §7 or flag name in it), so the 12-24 and 12-25 findings wait on a question nobody put to the owner.
* paths-inventory's deploy and boundary items (D1, D2, D6, D12, B2, B7) got neither a fix row nor a TO-DECIDE line. §Groups
  named owner questions for two of them ("whether any workstation or host still uses D1 or an old `deploy.sh`"), and those were never asked.
* Sources disagree and nobody has reconciled them: `--hold-sessions` (remove, then "kept" in §7, then remove again);
  `startOnNeed`/`readMin` (remove on 12-21, keep on 12-25); `bbr-bound` ("Delete … now", while the owner "leans yes" to it as a default);
  the byte recycle (the owner's "kept", 12-09, against §7's "now").
* Measure-first items wait on runs no row has scheduled: COMPLEXITY-SUMMARY says "Nothing here was measured on a phone over
  cellular", and its rows 4, 16, 38 and 43 each name a phone or host run that has not been queued.
