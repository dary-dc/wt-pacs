# wt-pacs: every design decision, made or pending (inventory for 2026-12-04)

Read 2026-12-01 ~14:45 UTC from `origin`, nothing run. Tips: `claude/reviews-2026-11-28` `aabe77bf8`,
`claude/work-ledger` `191514905`, `claude/eval-release` `1fdb51eb7`, `claude/cache-design-1130` `c1d5a876d`,
`claude/phone-run-2` `577b24be2` (phone round 2 not run yet at that tip).

**Labels on numbers**: M measured, T theory, D derived, S source. Each number keeps the fixture and cell its source
names. Where a source gives no number: "none". Anything this file infers rather than reads is marked *(inferred)*.

**Status words**:
* **decided**: the owner's word before 11-30, or an accepted ADR or rule.
* **answered 11-30 / 12-01**: quoted in the 11-30 queue's Amendment 1 or 2.
* **blanket yes**: the review table's "as recommended". It counts as answered only through Amendment 1's "I agree
  with the rest in here", which Amendment 2 reads as a yes (for PR 378). Coordination §Resume still lists "the ~100
  remaining rows … for after Friday, page by page" as open, so this reading is *(inferred)*; see D.2.
* **done**: the run or merge a yes asked for already happened.
* **provisional**: marked so by its page.
* **open**, **held**, **no / not now**: as they read.

**Source shorthands**:

| shorthand | means |
| --- | --- |
| `P:page #n` | `origin/claude/reviews-2026-11-28:docs/decisions/<page>.md` §2 item n |
| `RV` | `origin/claude/reviews-2026-11-28:docs/reviews-2026-11-27.md` (§1 is the table; §4 the results) |
| `Q30 Am1`, `Am2`, `SR` | `origin/claude/work-ledger:docs/queue-2026-11-30.md`: Amendment 1, Amendment 2, Standing rules |
| `CO` | `origin/claude/work-ledger:docs/lines/coordination.md` §Resume 2026-11-30 / §How the coordinator works |
| `ER:` | `origin/claude/eval-release:` followed by a path |
| `CP §11.x` | `origin/claude/cache-design-1130:docs/client/evidence/cache-plan.md` |
| `QS:ROW` | `origin/claude/work-ledger:docs/queue/<ROW>.md` §Result |

**Fixtures behind nearly every number**: 19 DBT volumes of one dataset, three of them timed (`dbts_a1`, `dbts_b1`,
`dbts_c1`); breast ultrasound only `usb_cine` and `usb_cine_rgb` (lossy-sourced, so a function check only) plus
sound non-breast sweeps; 4-core cloud hosts with no GPU and software decode; a relay or netem, not a radio; one
premium phone on one home link, one evening (11-22). No Safari, no reader study, no second phone.

---

## A. The system in words: how a frame gets from disk to screen

```
PCS ──package──► receiver ──► <root>/<Study>/<Series>.sbnd + study.db ──► series-server (Rust)
                                         page-cache hit inline │ miss → io_uring ring
                                     WebTransport/QUIC, one shared stream ▼ (cubic-restart, opening ask, early SETTINGS)
browser: downloader worker ──(kept coded bytes? OPFS cache, D4)──► decoder workers (WebCodecs / dav1d / OpenJPH, XXH3)
        ──SharedArrayBuffer──► frame store (256 MiB window) + controller (want order) ──► WebGL2 painter ──► screen + label
exact frame on request: a second downloader, one decoder, checked bit for bit, label "✓ Lossless"
```

1. **Input (PCS → PACS).** The PCS, another team's component, parses DICOM, encodes, and sends one submission
   package per series. The receiver checks the package and stores it.
   * The PCS is the only writer of metadata, which gives the "E + F" sync shape (`pacs-sync` 4).
   * The receiver checks the PCS's BLAKE3 names and keeps XXH3 in its own database (`pacs-sync` 5).
   * The input layout follows the PCS's code ("layout A") until the PCS answers the note (`pacs-sync` 6, `pcs-note` 1).
2. **Encoding (the ingest).** Every series gets an *exact series*: lossless HTJ2K, RPCL order, an XXH3-64 digest per
   frame. A cine-like series also gets a *view*: lossy AV1 at Q 8, G 8, 4:0:0, cut to 10 bits when deeper (the
   depth cut). The Rust ingest writes both (`ingest-optimal-quality` 1). Q and G will come from the PCS's trigger
   (item 3). AV1 is used only for cine-like series (decided by 11-10).
3. **Disk (`.sbnd` series bundle).** One file per series: header, frame table, metadata JSON, then the coded frames
   back to back. A `study.db` (SQLite) sits beside it. The folder layout under the root is still a placeholder; the
   ADR `pacs-disk-layout.md` is proposed, not decided.
4. **Server read.** A frame already in the page cache is read inline. A miss goes to an io_uring ring
   (`disk-access.md`, accepted). Asks are served in the order they arrive, and the server takes no cancel (two
   accepted ADRs).
5. **Transport.**
   * WebTransport over QUIC is the one wire: no GET path, and the WebSocket is built but off (`transport-stack` 1, 3).
   * One shared stream carries all of a session's frames (`stream-shape.md`).
   * Congestion control is `cubic-restart`, with `bbr` as an option.
   * The first ask rides in the session URL (the opening ask), and the server sends its SETTINGS early.
   * This release adds "asks first" (#39) as a build row.
6. **Client downloader.** One worker owns the session, a record per frame, and the queue (asks, then the fill). It
   also holds the credits: a cap on frames dispatched and unacknowledged.
   * The **cache (D4)** is being built for this release. The downloader keeps every arrived frame's coded bytes in OPFS (a
     file per frame) and serves a revisit from them, never from the wire.
   * This settles "send once", "re-decoding allowed" and "exact frame cached too" (Amendments 1 and 2).
7. **Decoders.** Nested workers, dispatched to whichever is free first, `min(3, cores)` of them.
   * AV1 is decoded by WebCodecs (`prefer-software`), with dav1d-WASM after a refusal. HTJ2K is decoded by OpenJPH
     (WASM, single-threaded).
   * Exact frames are checked against their XXH3 digest before they are handed on.
   * A view frame decoded in hardware is shown unchecked (the owner's word of 11-23).
8. **View and painter.** A controller decides what is wanted and in what order. The owner's 11-30 design is a
   window ahead of the scroll, nearest first, dropping asks already passed; no slice is skipped.
   * A frame store keeps up to 256 MiB of decoded frames and lets the farthest go first.
   * A WebGL2 painter applies VOI (window/level).
   * These live either on the page (`?view=page`) or in one view worker (`?view=worker`). Which view ships is picked
     on 12-01 by phone round 2 (Amendment 2); the other is removed by a commit.
9. **What the reader sees.** The view first, labelled neutrally (for example "AV1 view · lossy · about N : 1",
   Amendment 1). The exact frame comes on request, labelled "✓ Lossless" only after its check passes.
   * FIT, a screen-sized exact picture first and then the full frame, becomes a release setting, off by
     default.
10. **Telemetry.** Off (rate 0). The safety report is decided "at once, over HTTP, to an nginx log" but not built.
    Live demo metrics on screen are the `DEMO-METRICS` row.

---

## B. Every decision, one row each

### B.1 Scope and foundations (they constrain everything below)

| id | area | the decision | status | alternatives weighed | impact evidence | source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 scope | product | Breast DBT and breast ultrasound only, stacks first. A "series" here means a cine-like stack (one consecutive dimension). | decided (11-22) | a general PACS; all modalities | none (scope) | CO §How "Product direction, settled"; ER:README.md §Purpose |
| F2 lossless | product | The final image is bit-exact: the exact frame is the original, checked bit for bit. Content and encoding are not levers in comparisons. | decided | a visually lossless final image | none (a constraint) | CO §How; ER:README.md §Purpose |
| F3 target | product | The target is a phone on a lossy wireless link. A faster fill and lower latency both count. No TCP for the fill unless proven. | decided 11-11 | a desktop target; TCP | none | ER:docs/client/design.md §Decided |
| F4 approach | delivery | Every reader first sees a lossy AV1 view. The exact HTJ2K frame comes whole on explicit request. The residual idea is dropped. ARCHITECTURE calls this "the main candidate … not yet a final product decision". | decided 11-09 | view only (A); exact only (B); view then the whole exact series (C2); residual | view bytes 0.07–0.22 of exact at Q 8, M, 3 timed volumes | ER:docs/ARCHITECTURE.md §The product; design.md §Decided |
| F5 AV1 scope | codec | AV1 only for cine-like series. No low-resolution preview: a preview is tiny or full size. XXH3-64 is the frame check. | decided by 11-10 | AV1 for single frames; low-res preview; SHA-256 | XXH3 chosen because SHA-256 hashing cost 16–41 % of HTJ2K CPU, M (levers row 136) | design.md §Decided; ER:docs/defaults.md (frame digest) |
| F6 depth cut | codec | A view deeper than 10 bits is coded at 10 bits. D ≤ 10 is coded at its own depth. No top/low split. | decided 11-09 | a split into top and low streams; the stored form | rounding ≤ 2^(D−11), S (definition) | design.md §Decided; glossary "depth cut" |
| F7 > 12 bits | codec | Frames up to 12 bits are filled. Over 12 bits waits for "fit plus tiles". | decided 10-10; reaffirmed `non-cine-series` 5 | tiles now | none | P:non-cine-series #5 |
| F8 web first | client | The browser is the approach. Native is paused, kept as an experimental crate off the served path. | decided 11-15 | native client | none | design.md §Decided; P:paused-lines #1 |
| F9 engines | client | Optimise for Chromium first; Firefox later. Engine statement: Chromium and Firefox desktop measured, Safari not. | decided 10-31; statement blanket yes | Safari first | none | design.md §Decided; P:engines #1 |
| F10 name | release | The release is the "evaluation release", in the state "bench-verified", with a line saying "for technical evaluation …; not a medical device". | answered 11-30 | "production ready"; "demo ready" | none | P:final-state #1; Q30 Am1 |
| F11 hardware view | integrity | A view frame decoded in hardware is shown unchecked. The exact frame stays checked. | decided 11-23 ~02:00 | check every view frame (8-bit forms) | no browser returns hardware frames at full precision, S | RV §2; P:frame-integrity §1 |
| F12 how we judge | method | Every product change is timed interleaved against its parent, and a slowdown blocks it. Every lossy comparison reports PSNR and SSIM beside the noise rule. A measured winner with no trade-off becomes default without asking. | answered 11-30 (standing rules) | sequential before/after (once measured +8.1 % on a tie) | none | Q30 SR; CO §How; CLAUDE.md §Measurement |
| F13 residue | cache | Whatever a persistent store leaves on a device is assumed removed by us or another process: an assumption, not designed in this release. | answered 11-30 | a deployment policy first (`cache` 5, option F) | none | Q30 SR |

### B.2 Input, ingest and the PCS contract

| id | area | the decision | status | alternatives weighed | impact evidence | source |
| --- | --- | --- | --- | --- | --- | --- |
| pacs-sync #1–3 | receive path | Merge PR 407 (one study-DB schema, XXH3 as TEXT), PR 422 (signed-source tests), PR 417 (hash bridge reconciled). | done | XXH3 as INTEGER (8 B a group smaller) | 51 tests, 5 mutants killed, M | P:pacs-sync #1–3 |
| pacs-sync #4 | sync | One writer, the PCS: no metadata edits at the PACS, so the sync shape is E (full snapshot) + F (anti-entropy). | blanket yes | A + F (+ G) delta with preconditions; B; D (as built) | E 35 KB against B 10–11 KB, one RTT apart, M (one CT fix, #223); E+F otherwise T | P:pacs-sync #4, §3 |
| pacs-sync #5 | integrity | Hash bridge (a): the receiver checks the PCS's BLAKE3 names; our DB keeps XXH3. | blanket yes | (b), (c): miss rot at rest at the PCS | none | P:pacs-sync #5 |
| pacs-sync #6 | layout | Layout A, following the PCS's code at `e105214`, until the PCS answers. | blanket yes, provisional on the PCS | the PDF's layout B | none | P:pacs-sync #6 |
| pacs-sync #7 | defaults | The design state's §14 defaults as one: D3 receiver words, D5 a row per group, D6 a compressed ready row, D7 rusqlite 0.41, D9 an outbox directory, D10 #142's id choices, D13 polling. | blanket yes | each separately | none | P:pacs-sync #7 |
| pacs-sync #8 | code | One reader of the parser's group file, queued, not built. Today the two readers disagree on a duplicate key. | blanket yes, not built | two readers | read, not run | P:pacs-sync #8 |
| pacs-sync #9 | metadata | Viewer metadata (spacing, frame of reference): not now. | no, not now | — | none | P:pacs-sync #9 |
| delivery profile | transport in | The package travels by resumable HTTPS (built on loopback) or by the PCS's rsync proposal. `incoming/` cleared or a kept mirror depends on the PCS's answers. | open | package/HTTPS; rsync P3/P4 | rsync's E (P4) holds only with zstd and a listing ≤ 34 KB (ct), D | P:pacs-sync §3; ER:docs/adr/pcs-transfer.md (proposed) |
| pcs-note #1 ★ | contract | Send one note to the PCS team (folds five drafts), with a request for two breast ultrasound clips (as delivered, and lossless-sourced). | recommended yes; the owner's action; not known to be sent *(inferred)* | five separate notes | none; it unblocks pacs-sync 6, ingest 3, 4, 9, exact-layout 2, non-cine 3, us-dbt 2 | P:pcs-note #1; RV §3 C |
| ingest #1 | ingest | The Rust ingest (`from-parser --optimal-quality`) writes the view and exact pair. The Python ingest stays the byte-identical reference. | blanket yes | P: `from_dicom.py --lossy` (~40 lines) | byte-identical on 6 synthetic sets and `dbts_a1`, M | P:ingest-optimal-quality #1 |
| ingest #2 | ingest | A signed source over 10 bits gets the exact series only (S2). | blanket yes | S1: cut after the offset | refusal by name, M (tests) | P:ingest-optimal-quality #2 |
| ingest #3 | codec | Q and G come from the PCS's trigger, with no product default. Q 8 and G 8 are placeholders. | blanket yes | P2 a file in the PCS tree; P3 a site file | G: at Q 8 a group barely pays, at Q 24 it halves view bytes, M (PR 321, one run); G 8 chosen by no measurement | P:ingest-optimal-quality #3; ER:docs/defaults.md |
| ingest #4 | contract | The PCS does not code the view itself. | blanket yes | I3: the PCS codes it | none | P:ingest-optimal-quality #4 |
| ingest #5, #6 | ids | Id grammar F1, after pacs-sync 7. F2, the view's own id (role in the URL or a second grammar), is decided with the store layout. | #5 blanket yes; #6 **open** | — | `pairOf` refuses every id with `~`, M (PR 421) | P:ingest-optimal-quality #5, #6 |
| ingest #7 | ingest | A late instance rewrites both series (F3). | blanket yes | a partial re-code | none | P:ingest-optimal-quality #7 |
| ingest #8 | ingest | A decode-back guard: refuse a view frame whose error exceeds a bound. | yes, queued, not built | shape check only (today); reconstruction digest | the full check set +48 to +60 % ingest time, M (I2-RUN), so it fails 10 % and 25 % budgets | P:ingest-optimal-quality #8 |
| ingest #9–11 | ingest | PRs 413, 421 merged. The σ_min and G notes go into the PCS note. | done / → pcs-note | — | σ_min port equals `quality.sigma` on 875/875 frames, M | P:ingest-optimal-quality #9–11 |
| HTJ2K settings | codec | 5 decompositions, 64 × 64 code blocks, RPCL order, no precincts, one layer, one tile, SIZ at the series' depth. | decided (measured) | 35 settings swept | "no setting 0.5 % under the served profile", M (9 series) | ER:docs/defaults.md §Ingest: the exact series |
| AV1 settings | codec | 4:0:0, `--threads=1`, `--cpu-used=6`, no alt-ref, lookahead 0, quantizer held at Q. | mixed: some measured, speed and passes "none" | 4:2:0; alt-ref | 4:2:0 costs +0.20–0.23 % bytes, M (lossless only); speed: none | ER:docs/defaults.md §Ingest: the view |
| two writers | code | The two optimal-quality writers disagree above 10 bits: `ingest.py` codes 12 bits; the product cuts or refuses. | open (a finding) | — | read, not run | QS:SIMPLIFY-AUDIT; ER:docs/defaults.md §What this table finds |
| us-dbt #1 | scope | Premise 2 retired: ultrasound is judged by its own properties, not carried from DBT by theory. | blanket yes | carry by theory | view 0.34 of exact on the sound sweeps; G 16 +23 %, M | P:us-dbt-carry #1 |
| us-dbt #2 | contract | Ask the PCS about a clip's source first: lossy flag, photometric, colour data, the scanner's stream. | blanket yes (in pcs-note) | — | 997 of 1 000 archive clips flagged lossy, 979 colour-typed, M on headers | P:us-dbt-carry #2 |
| us-dbt #4–7 | delivery | A clip has its own switch: exact alone where goodput ≥ exact-frame bytes × frame rate, to be tested. Its fill is measured as time to stall-free play. Colour clips get exact only. The sound clips `uscine_crc1`…`3` are used. | blanket yes; the switch is theory to test | DBT's G★ rule applied to clips | none measured (T) | P:us-dbt-carry #4–7 |
| us-dbt #8 | wording | The value statement keeps "study"; the status line says "stacks and clips". | blanket yes | — | none | P:us-dbt-carry #8 |
| non-cine #1 | delivery | Large single frames (synthesized 2D, a 2D mammogram) get the exact frame alone, whole; no AV1 view. | blanket yes | V an AV1 view; L a level first; R regions; H every view's level first | W: 2.2–2.3 s first picture at mobile p10 18 Mbit/s, 0.25–0.34 s on Wi-Fi median, D (`ffdm_d`) | P:non-cine-series #1, §3 |
| non-cine #2 | delivery | A level picture first: run the one cell, adopt nothing. | blanket yes; run not queued | — | L level 2 at ×0.09–0.27 of today's first exact picture, M (`ffdm_d`, 5/20/50 Mbit/s) | P:non-cine-series #2 |
| non-cine #3 | ingest | Stills are a stack of exact frames. Three ingest refusals become PCS questions. | blanket yes | C: coded-bytes stills (reopens XXH3) | "a real ultrasound exam is refused at the ingest", read, not run | P:non-cine-series #3 |
| non-cine #4 | paint | The painter refuses a frame over `MAX_TEXTURE_SIZE` by name (row RELEASE-TEXTURE). | answered 11-30 | split over textures (later) | none | P:non-cine-series #4; Q30 Am1 |

### B.3 Server, disk and transport

| id | area | the decision | status | alternatives weighed | impact evidence | source |
| --- | --- | --- | --- | --- | --- | --- |
| sbnd | disk | One `.sbnd` per series: header, frame table, metadata JSON, coded frames back to back, no padding, no `fsync` in `pack-series`. Serving tree `<root>/<Study>/<Series>.sbnd`. | built; tree a placeholder (none); no-`fsync` untested | aligned frames; packed variants | writer buffer 8 KiB, a tie, M | ER:docs/glossary.md; ER:docs/defaults.md §Ingest: the receiver |
| pacs-disk-layout | disk | One hashed level of 256 folders from the study UID; no date in the path. | **open** (proposed, for review) | dated paths | §5 protocols run 10-26 (numbers not read here) | ER:docs/adr/pacs-disk-layout.md |
| disk-access | server | A page-cache hit is read inline; a miss goes to an io_uring ring (a pool is the kill switch); 4 slots. | decided (ADR accepted) | a thread pool; every read through the ring | ring on a miss against the pool: −56/−70/−75 % CPU per miss at depth 1/4/16, M; slots 2 → 4: +37 %, M | ER:docs/adr/disk-access.md |
| server order | server | The server serves asks in arrival order and takes no cancel; the client orders its want. | decided (2 ADRs accepted) | server-side ordering or cancel | not read here | ER:docs/adr/reject-server-ordering.md, reject-server-cancel.md |
| stream shape | transport | One shared uni stream per session (`--stream-mode shared`). | decided (ADR accepted) | a stream per frame (P); Q | P trails S by 10–25 %, M; per-frame ×1.55/×1.70 worse on an ask during a fill, M (`dbts_b1`, page-runs) | ER:docs/adr/stream-shape.md; P:transport-stack (run) |
| transport #1 | transport | WebTransport is the one wire; no GET path. | blanket yes (kept after the run) | HTTP/3 or HTTP/2 fetch with a GET path; WebSocket-first; a race | H3-fill on an ask during a fill ×0.548 PUB / ×0.525 LTE, and CR ×0.630 for H3-frame, M; but H3 server CPU ×1.07–1.11 and client CPU ×1.63–1.67 a GB, M | P:transport-stack #1, §3 |
| transport #2 / #39 | transport | "Asks first" under a 6 MiB send window (#39), a WebTransport flag, gets the fetch arms' ask gain. Becomes a build row (RELEASE-ASKS-FIRST). | done (run); build row in this release | one queue (TW); per-frame streams (PF) | an ask during a fill ×0.780 (AD-PUB), ×0.535 (AD-LTE); CR fill ×0.676, M, 14 rounds, `dbts_b1` HTJ2K | P:transport-stack #2, #6; Q30 rows |
| transport #3 | transport | WebSocket built and off. In this release it becomes selectable from the URL for comparison, off by default (RELEASE-WS-SWITCH). | answered 12-01 | WebSocket-first; a race | an ask after 5 s silence ×1.391/×1.635 slower; server CPU a GB ×0.145, M | P:transport-stack #3; Q30 Am2 |
| transport #4 | deploy | Host networking: the page kept it a proposal; Amendment 2 says the deploy uses the host network. | answered 12-01 | publish ports (forwarded) | none (unmeasured in forwarded mode) | P:transport-stack #4; Q30 Am2 |
| transport #5 | transport | The initial window stays quinn's 12 000 B; 32 packets (38 400 B) opt-in. Later link work. | answered 12-01 | 38 400 B default | 38 400: −28 to −33 % at one RTT, a BBR slowdown unexplained, M | P:transport-stack #5; Q30 Am2 |
| transport #7 / CC | transport | `cubic-restart` the default; `bbr` stays an option, not withdrawn by the phone's two failures. | decided 11-11; #7 blanket yes; Am2 keeps it | BBR default; `bbr-bound` | −4.6 to −6.6 s a fill after a dropped blink, a tie otherwise, M | P:transport-stack #7; ER:docs/transport/transport-conclusions.md |
| transport #6 | transport | PR 254's held defaults as its appendix reads: #39 yes, #96 (the one queue) held. | as the table; #96 held | — | see #39 | P:transport-stack #6; P:asking #4 |
| opening ask | transport | The first ask or fill rides in the session URL; on by default. | decided 10-02 | ask on the control stream | −1.13 RTT to the first frame; −1.52 at 4× CPU cap, M | ER:docs/ARCHITECTURE.md §The opening ask |
| early SETTINGS | transport | The server's SETTINGS go in its handshake flight (crate patch). | decided | after the handshake | Chrome ready 169 against 251 ms at 1 % loss, M | ER:docs/ARCHITECTURE.md §Early SETTINGS |
| dial before pair | client/transport | Dial the session before pairing the series (IMPROVE-1, PR 448). | adopted by rule (no regression) | — | −2.0 to −2.3 round trips, M | RV §4 IMPROVE-1 |
| idle sessions | transport | A keep-alive pair holds a session while the user reads; built, off. | open (ADR proposed) | library's 30 s idle | container-measured (number not read) | ER:docs/adr/transport-idle-sessions.md |
| defaults table | release | 120 shipped defaults listed: 44 measured, 47 "none" (each with why), 21 theory, 5 owner. Condition 3 reworded to "every default chosen by measurement or named as not". | answered 11-30 (row A) | claim every default measured | counts as listed, D | ER:docs/defaults.md; RV §1 row A |

### B.4 Delivery: what is sent, per link and phone

| id | area | the decision | status | alternatives weighed | impact evidence | source |
| --- | --- | --- | --- | --- | --- | --- |
| delivery #1 | delivery | The view, then the exact frame on request (A + C1), on every link and phone class. This is the release's default. | blanket yes; Am2 keeps it for this release | B exact only; C2 view then the whole exact series; FIT | wire-bound links: B ÷ A ×2.7–2.8 CR, ×9.4–14.0 LTE, ×15.2–16.7 LOSS, M (`dbts_a1`/`c1`, cloud relay, 1 080 loads); session bytes: A lowest on `dbts_a1` 4.83 MB (×14.6 under B), M | P:delivery-per-link #1 and *Read against the second run*; Q30 Am2 |
| delivery #2 | delivery | B (exact series alone) is not a default on fast clean links, for now. | blanket yes | B where goodput > G★ | on the one phone, B ÷ A 0.51–0.77, M; cloud switch picked the view every load, M | P:delivery-per-link #2 |
| delivery #3 | delivery | C2 (the whole exact series after the view) is not offered; it stays a lab lever. | blanket yes | C2 | C2 ends no sooner than B (×0.995–1.002), at 1.07–1.22× B's bytes, M/D | P:delivery-per-link #3 |
| delivery #4 / view needed | delivery | A second run with FIT as the HTJ2K-only control. Verdict: a view **is** needed on every lossy and long-RTT link. | done | "no view needed" (would have voided many pages) | see #1 | P:delivery-per-link #4; RV §1 row H |
| FIT | delivery | FIT: an exact screen-sized level first, then the full frame. A release setting (FIT-SWITCH), not the default. Used by PREVIEW-PROTOCOL. | answered 12-01 | A; B | FIT ÷ A ×0.47 CLEAN, ×0.55 PUB, ×1.12 CR, ×2.35 LOSS on `dbts_b1`, at ×1.25 A's bytes, M; on level-0 volumes FIT is B; lowest session cost on `dbts_b1` (84.98 MB, ×3.4 under B), M | Q30 Am2; P:delivery-per-link *Read against the second run* |
| C1 latency | delivery | The exact frame on request is the product's on-demand path. | decided (part of F4) | — | 0.19–0.46 s on short RTT; 6.2–7.1 s at 800 ms, M (cloud); 216.5 ms on the phone against 80–130 predicted, M | P:delivery-per-link §2–3; README §Contradictions 1 |
| route #1 | phone | The view first on every phone; no table per device class, no probe before the fill. | blanket yes | 4.2 exact always; 4.3 class table; 4.4 probe; 4.5 a switch; 4.6 a split fill | round phone, ~600 Mbit/s Wi-Fi, `dbts_b1`: view fill **3.68 s** against exact **1.74 s**, M | P:phone-decode-route #1, §3 |
| route #2, #3 | phone | The load record carries G and the rule's pick. The switch and split are run in the cloud first. | blanket yes; #3 done | — | the switch picked the view every load; the split ×1.15–1.25 of A on CR, gain not shown, M | P:phone-decode-route #2, #3 |
| route #4, #5 | phone | No B by default on phones. No decoder count per form: `min(3, cores)` everywhere. | no, for now | B on; HTJ2K one decoder more | B buys 1.94 s for 84 MB on `dbts_b1`, D on M; a third decoder won 7/7 on four cores, M (cloud only) | P:phone-decode-route #4, #5; ER:docs/defaults.md |
| route #6, #9 | phone | No hardware view now (B1); "hardware paints, software confirms" (4.7) closed as dominated. | no, for now | an 8-bit checked form; a 4:2:0 10-bit hardware form | 4:0:0 failed at flush, M (256 × 256 only); 10-bit forms came back 8-bit RGBA on the phone, M | P:phone-decode-route #6, #9 |
| route #7 | phone | M17 (lossy against lossless HTJ2K) and M5 at a volume's size: two builds, then phone cells. | yes, as builds for the next queue | — | Lossy HTJ2K's 0.78 prediction struck: 1.12–1.21×, M | P:phone-decode-route #7; RV §4 Client queue |
| route #8 ★ | phone | Cell 1 on one middle-band phone through a real-device cloud (the owner opens the trial). | yes; owner action, not done *(inferred)* | — | the class table stays D, ×3.6–5.2 wide | P:phone-decode-route #8 |
| route #10 | phone | Held AV1 rows: release the decode audit's three checks; hold the rest. | blanket yes, as listed | — | none | P:phone-decode-route #10 |
| exact-layout #1–4 | exact frame | Layout 1 (three strips, D+T3) proposed, not built. Phone cells P1, P2 decide the build. P3 waits for the cache. | blanket yes / no as listed | D+T3 now; D+L★ | the Lossless wait ×0.923 on one link-bound cell of one volume, M (`dbts_b1`, 5 Mbit/s, 4× CPU) | P:exact-frame-layout #1–4 |
| exact-layout #5 / contradiction 2 | exact frame | Whether an exact level picture painted first (D+L★) counts as a forbidden "low-resolution preview". | **open, the owner's**; leaning: a screen-fitting level is "the ideal preview" for the HTJ2K-only arm | D only; D+L★ | first exact pixels ×0.264; but 46.9 dB from the original at screen size; applies to 1 of 19 DBT volumes upright on 1080 × 2400, M/D | P:exact-frame-layout #5; RV §1 row C; CO §Resume (leaning) |
| preview vs preview | delivery | Compare the screen-fitting level picture against the AV1 view on the same metrics. | protocol row in this release; run held | — | none yet | Q30 rows PREVIEW-PROTOCOL/RUN; CO §Resume |

### B.5 What the view claims, and the integrity checks

| id | area | the decision | status | alternatives weighed | impact evidence | source |
| --- | --- | --- | --- | --- | --- | --- |
| VL #1 | claim | Option A: the view claims no visibility and no diagnostic quality. The exact frame is the only quality promise. | blanket yes | B noise rule; C added error; D task-bounded; E, F, G | Q 8: 0.07–0.24 of HTJ2K bytes, M (19 volumes); D 0.26–0.59; C 0.48–0.77, M | P:visually-lossless #1, §3 |
| VL #2 / label | label | A neutral label, for example "AV1 view"; the facts "lossy AV1 · about N : 1" (RELEASE-LABEL). | answered 11-30 (wording changed from "Optimal quality") | "Optimal quality" | N at Q 8 is 20.7–37.5 : 1 (12-bit), 11.9–29.4 : 1 (10-bit), M | P:visually-lossless #2; Q30 Am1 |
| VL #3 / dwell | delivery | The exact frame without a request, on a dwell (EXACT-UNASKED, PR 440 merged; row E: a draft PR). | yes to the direction; not built | an explicit request only | a dwell's exact frame 1.09–2.11 MB, 1.18–2.79 s on CLEAN/PUB/LTE, D | P:visually-lossless #3; RV §1 row E |
| VL #4–10 | claim | No bar for the noise anchor. Q 8 kept and labelled (interim). Bytes quoted at Q 8. No temporal denoise. Drop "also for diagnosis". D not the Q. No model observer for now. | blanket yes / no as listed | — | denoise −5 to −6 % at equal PSNR, one volume, M | P:visually-lossless #4–10 |
| FI #1 | label | Five label states. State 1 describes the view, not a check. "Lossless unavailable" is split from "Lossless check failed". | blanket yes | today's wording; a ✓ on the view | none | P:frame-integrity #1 |
| FI #2 | integrity | A frame that fails its check clears the canvas and stays withheld, never revealed (PR 438, conflicted; RELEASE-FIX-438 in this release). | blanket yes | paint under a red mark; fetch the exact frame unasked | none | P:frame-integrity #2 |
| FI #3, #4 | integrity | No frame stored without a digest. A digest over `metadata.json`, checked when a series opens. | blanket yes | — | none | P:frame-integrity #3, #4 |
| FI #5 = reports #6 | integrity | A coded-bytes digest, with the server re-checking a reported frame, built after the safety report's carrier is named. | provisional | before every decode; none | none | P:frame-integrity #5; P:reports #6 |
| FI #6 | integrity | PR 368: the reconstruction digest on software-decoded view frames only; the label does not claim it. | blanket yes, after a fix row; port held | no view check at all | costs: fill +1.9–3.7 %, first picture +3.5–7.8 %, M (I1) | P:frame-integrity #6 |
| FI #7 | integrity | A lost exact ask is asked once more (PR 378 → RELEASE-PORT-378). | answered 12-01 | none; unbounded re-asks | none | P:frame-integrity #7; Q30 Am2 |
| FI #8 | integrity | A replaced decoder's group is asked again once, from its keyframe. | blanket yes | fail up to G − 1 frames by name | none | P:frame-integrity #8 |
| us-dbt #3 | label | The exact frame of a lossy-sourced clip is labelled "Original, source lossy", not "Lossless". | blanket yes | "✓ Lossless" | none | P:us-dbt-carry #3 |
| safety path | integrity | On a mismatch: decode again, then block, tell the reader in that view, and send a safety report at once (never sampled). | decided 11-14; not built | paint and mark (today's tip) | none | ER:docs/adr/exactness-in-production.md; design.md §Decided |

### B.6 What a view asks for, and memory

| id | area | the decision | status | alternatives weighed | impact evidence | source |
| --- | --- | --- | --- | --- | --- | --- |
| scroll window | asking | Movement is by scroll, not random jumps. A window ahead of the reader shrinks naturally when the scroll outruns the link: nearest first in the scroll's direction, passed asks dropped. Stride "later; keep it simple for now". | answered 11-30 (20:35) | random-jump design; stride | none (direction) | Q30 Am1 |
| asking #1 | asking | One key, a frame's need time. "Behind first" while moving becomes the store's default (a build row). | provisional yes; P1 holds, the model's mechanism refuted | centred (as built); ¾ ahead; the struck split | wait a leg: 5.23 against 6.14 s (legs 20), 19.19 against 20.06 s (legs 40), M (`dbts_b1` exact, page view, W = 15) | P:asking #1 |
| asking #2, #2b | asking | No slice skipped in DBT and US stacks (IHE RAD TF-2). A scroll-bar thumb drag is a jump. | blanket yes | the accepted stride ADR's skipping | none (S: IHE) | P:asking #2, #2b |
| asking #3 | asking | `waitAhead` off; `span` and `holdEveryOther` removed. | blanket yes | keep them as levers | k = 2, 4 made DBT at 5 Mbit/s worse by +1.7 to +5.2 s, M | P:asking #3 |
| asking #4 | transport | PR 96 (the one queue) held. | held | — | its lever is not in the rig | P:asking #4 |
| memory window | memory | 256 MiB of decoded frames a tab, farthest let go first. Amendment 2: monitor "even finer"; 256 MiB is the line above which a cost is counted. | answered 12-01; the size itself is "assumed" | per-device size | whole groups run at 260 MiB against 256, M | Q30 Am2; P:cache #4; ER:docs/defaults.md `VIEW_MEMORY` |
| whole groups | asking | The want widens to whole AV1 groups (IMPROVE-1, PR 446). | adopted by rule | — | forward refetch 268 → 34 frames, backward 280 → 40, M | RV §4 IMPROVE-1 |
| decode overlap | client | Decode overlaps the wire (PR 447). | adopted by rule | — | fill −10 to −19 % against −14 to −27 % predicted; host at 2.9–3.6 of 4 cores, M | RV §4 IMPROVE-1 |
| refill head | asking | After an ask, the rest of the fill is re-asked from the asked frame's head. | decided 10-15 (rule) | — | not read here | design.md §Decided |
| in-tab refetches | asking | The two-frame rock and a group restarting at its keyframe are bugs, diagnosed by WINDOW-REFETCH-DIAGNOSIS. | open (a row in this release) | — | rock: 10 of 96 starts refetched at W = 15, M | CO §Resume; CP §11.1 |

### B.7 Client architecture, view, decode and paint

| id | area | the decision | status | alternatives weighed | impact evidence | source |
| --- | --- | --- | --- | --- | --- | --- |
| downloader | client | One downloader worker owns the session, the records and the queue. Decoders are nested workers fed first-free. Pixels are moved, never copied. | decided, built | two orchestrators (page and worker) | a cloned 8 MB frame costs the page 80× a transferred one; WASM heap 517 against 108 MB, M | ER:docs/ARCHITECTURE.md §Why a downloader, §The shape |
| which view | view | One view ships in this release, picked by phone round 2 (cells 3, D, W, M). The other is removed by commit, with a tag at its last commit. A tie picks the worker unless it costs more; a worker win on first picture alone is a tie. | answered 12-01; pick pending today | page view; view worker | busy page: page view dropped 7 of 100 cine frames, worker 0 (24/24 pairs), M (one phone); first picture +8.6 ms [−4.2, +27.1], not binding; phone +1.45 GiB after worker loads, unexplained, M | Q30 Am2; P:view-target #1, #3, §3 |
| view-target #2 (P6) | view | The start's order is the code; four settings removed. | blanket yes | — | without the fix the worker is behind in 3 cloud cells, M | P:view-target #2 |
| view-target #4, #5 | view | Cell 3 under one condition is in round 2. The worker's open table blocks nothing. | blanket yes | — | none | P:view-target #4, #5 |
| simplification | release | SIMPLIFY-AUDIT: twelve lines, all yes except R4 (native kept, not removed). Raw logs, the H3 upload path and settled-experiment settings are removed. `lab/` stays off `main` in this release. | answered 12-01 | keep | release ~29 000 product lines, ~96 000 lab, read; cache build −669 lines, D | QS:SIMPLIFY-AUDIT; Q30 Am2 |
| AV1 route | decode | WebCodecs first (`prefer-software`, `optimizeForLatency`); dav1d after a refusal or above 10 bits. | decided 11-11 | hardware decode | `optimizeForLatency` 7–28 % faster a frame, M; `prefer-software`: "no reason recorded" | design.md §Decided; ER:docs/defaults.md |
| client-calls #3 | decode | dav1d fetched only on need, form (c). | provisional yes (after a re-read) | form (a): fetched three times | −0.24 to −0.64 MB a page, T; 128 ms off the first picture on the rig | P:client-calls #3 |
| client-calls #1 | decode | `pixels: "transfer"` stays off; cell T queued. | blanket yes | on | none (never run) | P:client-calls #1 |
| client-calls #2, #7, #8 | client | `readMin`'s fix restored, off by default (PR 439). PRs 418, 419 merged. | done | — | worker flake ~1 in 100 runs | P:client-calls #2, #7, #8 |
| client-calls #4–6 | paint | A wake before the exact ask; the WebGL painter on a real GPU; a WebGPU painter. | stopped: a phone or GPU decides; WebGPU no | — | `lab/paint-floor`: gl 0.34 against 2d 7.55 ms, M (cloud, software GL) | P:client-calls #4–6 |
| client-calls #9 (S5) | UI | `client` and `view` move off the reader's status line into `?overlay=1`. | blanket yes (held in EVAL-RELEASE) | — | none | P:client-calls #9 |
| paint | paint | WebGL2 painter in a worker; VOI is part of paint. | decided 10-28 | 2D canvas | gl 0.34 against 2d 7.55 ms, M (route only) | design.md §Decided; ER:docs/defaults.md |
| two clients | client | Two product clients, TS and WASM; TS is the default. | decided 10-16 | one client | fill 120 against 125 ms, a tie, M | design.md §Decided; ER:docs/defaults.md |
| live metrics | demo | An on-screen panel: window filled, frames cached, render and download time, bandwidth, round trip, loss (DEMO-METRICS). | answered 11-30 | the final report only | none | Q30 Am1 |
| cine timer | client | The product's cine is a page timer; round 2 times the worker's own timer. | open (a finding) | — | none | QS:SIMPLIFY-AUDIT |
| engines #2 | client | The Firefox G = 8 failure is the client's: an inter frame must take its keyframe's layout (RELEASE-FIX-LAYOUT). | done (traced); fix in this release | an engine condition | 0 inter frames reached a VideoDecoder in 6 runs; none came back wrong, M | P:engines #2, #3 |
| engines #4 / ring | memory | The ring of slots on Firefox: memory held, but it misses the fill bar, so it does not qualify there. Lever 2 is the owner's (row D). | **open, the owner's** | `today`; `disk` | fill ÷ today ×1.241 [1.130–1.430], M (Firefox 160.0.1, 12 rounds); 0.85 on 155.0 not reproduced | P:engines #4; RV §1 row D |
| engines #5, #6 | client | Safari's first session order: the probe page, then one session, then the check page. Firefox for Android out of scope. | blanket yes | — | none (Safari unmeasured) | P:engines #5, #6 |
| paused lines | client | Native and the viewer stay paused. Native is recorded as the 10-bit checked hardware route. Native's lab settings move out of `window.rs` and `count.rs`. Option B (inside Cornerstone3D) not carried. The viewer PRs stay out. The slider stays. | blanket yes | resume either | none | P:paused-lines #1–7 |

### B.8 Cache (decided 11-30 to 12-01)

| id | area | the decision | status | alternatives weighed | impact evidence | source |
| --- | --- | --- | --- | --- | --- | --- |
| cache in | cache | The cache lands in this release ("it has to be in"). The page had said "off". | answered 11-30 | off until a store passes (`cache` 6) | refetch on scroll-back up to 35 of 50 frames twice (×1.7 the series); a reopen asks 23.2 MB again, D (`dbts_b1` view) | CO §Resume; P:cache #6 |
| D4 | cache | The downloader keeps every arrived frame's coded bytes in OPFS (`createWritable`, a file a frame), or in memory where OPFS refuses. A kept frame is served from its bytes and never asked of the wire. | design done, reviewed, no blocker; CACHE-BUILD-MINIMAL due | D1/D2 decoded in the view; D3 coded in memory only; D5 D4 plus decoded; D6 a bigger window | ~1 000 lines out, ~400 in, D; fill within 1.003× of no cache, M (desktop Chromium 158, synthetic frames, 3 volume shapes) | CP §11.4–11.6; QS:CACHE-DESIGN-1130-FIX-REVIEW, QS:CACHE-WRITE-CELLS |
| re-decode allowed | cache | Re-decoding from local coded bytes is allowed; the 10-10 "no re-decoding" rule is set aside for the cache. | answered 11-30 | decoded frames only | a revisit costs a decode, ~133–135 ms a frame on the phone, M | Q30 Am1; CP §11.11 q1 |
| exact cached | cache | The exact frame is cached too. | answered 11-30 | "never cached" (`design.md` §Rules) | C1 on CR took 6.2–7.1 s, M, now paid once | Q30 Am1; CP §11.11 q2 |
| view kept (a) | cache | A view frame is kept when its decode did not fail, guarded by an XXH3 of its stored bytes. | answered 12-01, provisional ("recs for now") | exact frames only | none (trust as on first arrival) | Q30 Am2; CP §11.11 q3 |
| decoded (b) | cache | Coded bytes only in this release; decoded frames are measured as an arm (D5), per device, later. | answered 12-01 | decoded on desktops now | desktop kept up decoded feeds of 136/189/172 MB/s; OPFS-ASYNC ceiling 380–402 MB/s; memory +77/+93 MiB on `b1`, M; a phone would need ~358 MB/s, D, against floors of 5 and 150 MB/s, S (Android CDD) | QS:CACHE-WRITE-CELLS; CP §11.2 R8 |
| no eviction (c) | cache | Nothing is evicted from the device's store. A full store keeps the series in memory for that tab. | answered 12-01 | evict the least recently opened series not held by a tab | none; quota on a phone is a later row | Q30 Am2; CP §11.11 q5 |
| store choice | cache | OPFS-ASYNC for coded frames, memory as the fallback. | design (owner's leaning) | OPFS-SYNC; IndexedDB; Cache Storage | reopen 0.53 ms cold, 0.57 warm a frame (Chromium); 4.6 ms (Firefox), M; passes every bar at S2 on Chromium, M; Firefox cells unrun | CP §11.4; P:cache §2 |
| cache #1–5 (page) | cache | Narrowed run done (Chromium only). Items 2 and 5 dropped. VOID rule. 256 MiB a tab. Nothing kept until a deployment sets a policy (superseded by F13 *(inferred)*). | done / blanket yes / superseded | — | OPFS-SYNC constant +87–90 MiB in the renderer; 0 SHA-256 mismatches after a passing XXH3, M | P:cache #1–5 |

### B.9 Reports and telemetry

| id | area | the decision | status | alternatives weighed | impact evidence | source |
| --- | --- | --- | --- | --- | --- | --- |
| telemetry off | telemetry | Telemetry is built for production but off (rate 0). Comparisons use client telemetry only. | decided 11-11 | on, sampled | none | design.md §Decided; P:reports #7 |
| reports #1 | telemetry | The receiver is NGINX, one log line per report. | blanket yes | RECEIVER, a validating process | 1.31–1.45 % of a core at 100 reports/s against 5.28–6.33 %, M | P:reports #1 |
| reports #2 | telemetry | Timing Y: send at the fill's end, plus a delta at hide. | provisional yes | H: at hide only | fill records 90/90 against 54/90, M | P:reports #2 |
| reports #3 | telemetry | The carrier is BEACON-Y unless a D5a-busy rerun with a race A/A says otherwise. | blanket yes (rerun) | KEEPALIVE-Y; SESSION | both reruns VOID by their A/A, M | P:reports #3 |
| reports #4, #5 | telemetry | The safety report goes at once over HTTP, never on the session alone. SESSION is not in the product wire. | blanket yes / no | SESSION | SESSION delivered 0 of 54 when no session opened, M; busy page: BEACON 9/18, KEEPALIVE 18/18, read beside a VOID cell | P:reports #4, #5 |
| reports #7–11 | telemetry | Rate 0; nginx log sink kept 30 days; nginx 1.31 at turn-on. No RECEIVER fallback log or cap. PR 370 kept open, not merged. | blanket yes / no as listed | — | none | P:reports #7–11 |

### B.10 Release and repository

| id | area | the decision | status | alternatives weighed | impact evidence | source |
| --- | --- | --- | --- | --- | --- | --- |
| u2m #1 / merge rule | release | Removals and structural PRs merge under the rule: reviewed by another session, gate green, `--no-ff` into `claude/eval-release`. Never `main`; the owner merges PR 450. | answered 11-30 | an owner's word for each | none | P:unified-to-main #1; Q30 SR, Am1 |
| u2m #2 | release | Port PRs 368 (provisional) and 378. | 378 answered 12-01; 368 held | — | see FI #6, #7 | P:unified-to-main #2; Q30 Am2 |
| u2m #3 | release | PRs 370, 309, 265 and 372 stay open, unmerged. | blanket yes | — | none | P:unified-to-main #3 |
| u2m #4 / archive | repository | PR 449 removes 36 `lab/` directories with no archive tags; docs point to the last commit that held each. The general archive policy is **not decided**. | answered 11-30 (PR 449); general policy open | an `archive/<name>` tag per experiment (11-04 rule) | 36 directories, 18 059 code lines, D | Q30 Am1; RV §4 |
| u2m #5 / PR 450 | release | The release waits on the four rows (all done). At 11-27, conditions 4 and 5 were unmet: CI was red on an unlisted skip (row B: stays red). | open | — | CI GATE OK in 882 s, M | RV §3 A; RV §1 row B |
| u2m #6 | docs | A findings row lists `docs/`'s doubled pairs. | held | — | none | P:unified-to-main #6 |
| repository #1–6 | repository | `docs/agents/` as one home (PR 404, option b). The tags are the archive index. Strip "Requested by" from 21 PR bodies ★. Dataset hub as release assets after a two-host digest check ★. The ledger never merges. PR-TIDY resumes. | blanket yes; ★ owner actions | — | demo series ~11 min of 4 cores each session, M | P:repository #1–6 |
| lab off main | repository | `lab/` stays off `main` under the absence check, and moves later by commit pointers, no new tags. | answered 12-01 (audit yes) | — | 96 047 lab lines, 11 of 59 gate steps, read | QS:SIMPLIFY-AUDIT |

---

## C. The decisions with the most impact

Ranked against `README.md` §Purpose: fast first picture, fast fill, low jump latency, least server and network
cost, a phone on lossy wireless, bit-exact final image. The ranking is this file's judgement *(inferred)*; each
number is a page's.

### 1. View first, exact on request (F4, delivery #1, route #1)

* **Why it ranks.** It decides how many bytes every session moves. On wire-bound links:
  * the exact series takes ×2.7–2.8 (CR), ×9.4–14.0 (LTE) and ×15.2–16.7 (LOSS) the view's fill time (M, cloud
    relay, `dbts_a1`/`c1`);
  * a session costs ×14.6 fewer bytes than exact-only on `dbts_a1` (M).
* **What it shaped.** The two-series store, the label, the pairing, the second downloader, AV1 in the ingest, and the
  whole "is the view lossless?" question.
* **Still open or unmeasured.**
  * Premise 1 (the wire binds, not the decode) is not tested on phones. On the one phone over ~600 Mbit/s home Wi-Fi,
    the exact series filled faster: 1.74 s against 3.68 s on `dbts_b1`, 15 of 15 rounds, median 0.705 (M).
  * The release is meant to run "mainly over home Wi-Fi". Its own default may lose on its own link
    *(inferred)*.
  * Links are not characterized yet.
* **Likely question.** "If the full-quality series loads faster on the phone over Wi-Fi, why send a lossy view at
  all?"

### 2. Lossless final image and what the checks prove (F2, F11, FI #1–#8)

* **Why it ranks.** It is the product's one quality promise. Every other choice is screened against it.
* **What it shaped.** XXH3 digests per frame, the five label states, withholding a failed frame, the safety report,
  and "Original, source lossy" for ultrasound.
* **The cost of checking the view.** The view check (PR 368) costs +1.9–3.7 % fill and +3.5–7.8 % first picture (M).
  The owner's 11-23 word lets a hardware-decoded view go unchecked.
* **Still open or unmeasured.**
  * The check ends at the samples handed to the painter, not the glass: GPU exactness is unmeasured.
  * The coded-bytes digest is provisional.
  * PR 438 (withhold) and PR 368 are not yet merged.
* **Likely question.** "What exactly does the green mark guarantee, and is the AV1 picture ever checked?"

### 3. The cache, D4: coded bytes in the downloader (B.8)

* **Why it ranks.** It turns "send each frame once" into a design property.
  * It removes up to ×1.7 the series' bytes on a scroll back, and the whole 23.2 MB on a reopen (D, `dbts_b1` view).
  * The exact frame is paid once (6.2–7.1 s on CR, M).
  * It shrinks the client by ~600 net lines (D).
* **What it shaped.** The cache moves from the view (decoded, a store worker) to the downloader (coded), so it works
  in either view. It lifts the 10-10 "no re-decoding" rule.
* **Still open or unmeasured.**
  * A phone's flash write rate, and decoded frames on phones.
  * Quota with no eviction.
  * Firefox's store cells.
  * The trust model for kept view frames (provisional).
  * Built for this release, not timed on a phone.
* **Likely question.** "Why keep compressed frames and decode again (~135 ms a slice on a phone) rather than keep
  the decoded pictures?"

### 4. Which view: page or view worker (which view, view-target)

* **Why it ranks.** Under a busy page, the page view dropped 7 of 100 cine frames and the worker 0 (M, one phone,
  24/24 pairs). The choice decides one of two code paths (~250 lines and half the check matrix, S).
* **What it shaped.** Where the controller, frame store and paint live, and the removal PR.
* **Still open or unmeasured.**
  * Decided today by phone round 2. Nothing in the pages above shows the result.
  * The phone's +1.45 GiB after worker loads is unexplained.
  * The first-picture guard (52 ms) is an assumption.
  * Desktop parity is being checked (cell D).
* **Likely question.** "Does moving everything into a worker make a jump faster?" The pages say no: a tie. It
  protects cine under a busy page.

### 5. The scroll window and the ask order (scroll window, asking #1–#3, whole groups)

* **Why it ranks.** It sets the latency of every jump and how a fill behaves when the reader outruns the link.
  * "Behind first" waited 0.4–1.2 s less a leg than centred (M, `dbts_b1` exact, W = 15).
  * Whole groups cut forward refetch from 268 to 34 frames (M).
* **What it shaped.** The controller's want order, the removal of `span`, `holdEveryOther` and `waitAhead`, and "no
  slice skipped".
* **Still open or unmeasured.**
  * The model's mechanism was refuted. Behind first is provisional (one volume, page view, the exact series, not the
    AV1 view).
  * No reader scroll data exists.
  * The 256 MiB size is assumed.
  * The owner's "stride later" sits beside IHE's "shall not skip" (D.3).
* **Likely question.** "What happens when the reader scrolls faster than the network?"

### 6. WebTransport as the one wire, with "asks first" (transport #1, #2/#39, opening ask, cubic-restart)

* **Why it ranks.**
  * Asks first brings an ask during a fill to ×0.535–0.780 and CR's fill to ×0.676 (M).
  * The opening ask saves −1.13 RTT to the first frame (M).
  * `cubic-restart` saves −4.6 to −6.6 s a fill after a blink (M).
* **What it shaped.** No GET path or CDN path; a Rust QUIC server; the WebSocket fallback only.
* **Still open or unmeasured.**
  * Host networking is unmeasured in forwarded mode.
  * Initial window and BBR are later work.
  * No radio, only a relay.
  * Safari's WebTransport is unknown.
* **Likely question.** "Why not plain HTTP/3 fetch, which every CDN and browser already serves?" The table's answer:
  H3-fill ties or wins some ask cells, but costs ×1.6 client CPU a GB, and a GET path is structural.

### 7. FIT and the level picture against "no low-resolution preview" (FIT, exact-layout #5)

* **Why it ranks.**
  * FIT filled `dbts_b1` at ×0.47–0.55 of the view's time on clean links (M).
  * D+L★ showed first exact pixels at ×0.264 (M).
* **What it shaped.** In this release FIT becomes a switch, and a "preview against preview" protocol is written.
* **Still open or unmeasured.**
  * Only 1 of 19 DBT volumes has frames larger than a phone screen upright.
  * The level picture is 46.9 dB from the original at screen size.
  * Contradiction 2 (is it a forbidden preview?) is still the owner's. The owner leans "screen-fitting resolution"
    is the ideal preview.
* **Likely question.** "Isn't this the low-resolution preview we said we would never do?"

### 8. What the view may claim, and Q 8 (VL #1, #2, #5)

* **Why it ranks.** It sets what the product tells a radiologist. Q 8 is 0.07–0.24 of the exact bytes (M), against
  0.26–0.59 for a bounded claim (D).
* **What it shaped.** A neutral label ("AV1 view", lossy, about N : 1). "Also for diagnosis" is dropped. The exact
  frame is the only promise.
* **Still open or unmeasured.** There is no reader study, and Q 8 and G 8 were chosen by no measurement.
* **Likely question.** "Is Q 8 good enough to read from?" The answer by design: no claim is made; ask for Lossless.

### 9. The PCS contract (pacs-sync #4–6, ingest #3, us-dbt #2, pcs-note)

* **Why it ranks.** It decides what can be ingested at all.
  * 997 of 1 000 archive ultrasound clips are flagged lossy and 979 are colour-typed. The ingest refuses them or
    serves them with no view (M on headers).
  * One writer makes sync simple (E + F).
* **What it shaped.** Q and G become PCS inputs; the BLAKE3/XXH3 bridge; layout A.
* **Still open or unmeasured.** The PCS note is not known to be sent. There is no lossless-sourced breast ultrasound
  clip, so no ultrasound number exists.
* **Likely question.** "Will a real ultrasound exam even get into the system?"

### 10. Decode on the phone (route #4–#6, AV1 route, decoder count)

* **Why it ranks.**
  * The phone's fill is decode-bound (decode floor 0.89–0.91 of the fill, ~133–135 ms a frame, M, one phone).
  * The decoder count `min(3, cores)` is measured only on 2- and 4-core cloud hosts.
* **What it shaped.** Software WebCodecs with a dav1d fallback; no hardware route; native held as the 10-bit
  hardware option.
* **Still open or unmeasured.** M17 (lossy HTJ2K) and M5 builds; a middle-band phone; Safari.
* **Likely question.** "Why not use the phone's AV1 hardware decoder?"

### 11. Server read path and cost (disk-access, stream shape)

* **Why it ranks.**
  * Ring-on-miss saves −56 to −75 % CPU per miss (M).
  * One shared stream beats a stream per frame by 10–25 % (M).
* **What it shaped.** An io_uring-based server; client-side ordering.
* **Still open or unmeasured.** "Lower server CPU than a DICOMweb frame retrieve" is shown only on CLEAN `dbts_a1`,
  and the retrieve side is theory.
* **Likely question.** "What does one reading session cost the server, against a standard DICOMweb PACS?"

### Small-looking decisions that constrain everything

* **F2, a bit-exact final image.** It screens out every lossy-only idea, sets XXH3 and the second series, and makes
  hardware views a recorded disadvantage.
* **F1, scope.** Breast DBT and ultrasound, stacks first. Half a DBT exam's pictures by count are single frames
  (non-cine #1, exact only). A real ultrasound exam is refused at the ingest today.
* **F5 and F6.** AV1 only for cine-like series, and the 10-bit depth cut: a 12-bit DBT view is never exact.
* **F12, the standing measurement rules.** Interleaved timing, a slowdown blocks, PSNR and SSIM reported. They
  decide what "adopt" means.
* **The pipeline's order.** The server serves in order and takes no cancel; the client owns the want order. Any
  prioritisation idea must live in the client.
* **One writer (the PCS).** Simplifies sync, but forbids metadata edits at the PACS.
* **No eviction, and a 256 MiB window.** Memory and quota behaviour on phones rests on these.
* **Chromium first.** Safari is unmeasured everywhere. iPhones are a large part of "a phone" *(inferred)*.
* **The release name.** "Evaluation release, bench-verified … not a medical device" sets what may be claimed.
* **The fixture limits.** Three timed DBT volumes, one phone, no Safari, no sound breast ultrasound clip. Every
  verdict above carries them.

---

## D. Gaps, contradictions, claims without evidence

### D.1 Decisions referenced but with no decision page

* **The cache, D4.** It lives in `CP §11` and the queue's amendments. `docs/decisions/cache.md` still recommends
  "off" and "decoded".
* **The scroll window** (Amendment 1, 20:35). `asking.md` predates it.
* **Which view.** Amendment 2 plus the VIEW-DECISION row: no status file and no result at read time.
* **FIT as a release setting.** Only `delivery-per-link`'s reading mentions FIT; FIT-SWITCH has no page.
* **The neutral label.** In Amendment 1 only.
* **Host networking for the deploy.** Amendment 2 against `transport-stack` #4.
* **The general archive policy.** Amendment 1: "not decided, trade-off asked first". Amendment 2 tags the removed
  view's last commit.
* **IMPROVE-1's three adoptions** (whole groups, decode overlap, dial before pair): adopted by rule, with no page.
* **SIMPLIFY-AUDIT's twelve lines.** In `docs/proposals/simplify-fable.md` §6.5 on `claude/simplify-audit-1130`, not
  a decision page.
* **The ring of slots, Firefox lever 2** (RV row D). No page; `frame-memory-ownership.md` evidence only.
* **Server-side and PACS-side choices with only proposed ADRs.**
  * `pacs-disk-layout.md`, `study-index.md` (MySQL), `pcs-transfer.md` and `metadata-updates.md`.
  * `display-metadata.md` and `viewer-metadata.md`, which conflict with each other.
  * `serving-by-uid.md` (seven owner questions) and `transport-idle-sessions.md`.
  * `resolution-fitting-for-large-frames.md`: accepted but blocked on an outside dependency.
* **The 47 "none" defaults** in `defaults.md`. Owners are named for G 8, Q 8, 256 MiB, the decoder count and
  `waitAhead`. The rest have no owner (client deadlines, `perDecoder`, `ASKS_AHEAD`, `POOL_CAP`, receiver caps,
  healthchecks).

### D.2 Status ambiguity

Amendment 1 says "I agree with the rest in here. I think we can simply proceed with them". Amendment 2 reads that as
answering `frame-integrity` 7 (PR 378). But `CO` §Resume, written 22:45 UTC on 11-30, after Amendment 1 at 18:20,
lists "the ~100 remaining rows of `docs/reviews-2026-11-27.md` §1 … for after Friday, page by page" as open.

Every **blanket yes** above therefore needs one word from the owner: are they answered or not *(inferred)*?

### D.3 Contradictions between sources (newer named)

1. **`design.md` on eval-release is stale** against several answers. It still says:
   * `?view=page` is the default (newer: `view-target` #1, then Amendment 2, one view picked 12-01);
   * the cache is "OPFS, decoded, no re-decoding" (newer: Amendment 1 and D4, coded and re-decoding allowed);
   * "the exact frame … never cached" (newer: Amendment 1, cached too);
   * "Hardware painting first with the check following is acceptable" (11-16; newer: `phone-decode-route` #9 closes
     4.7 as dominated, 11-23 word).
2. **The glossary on eval-release is stale.**
   * It defines *optimal quality* as "meant to be visually lossless" (newer: `visually-lossless` #1, claim nothing;
     Amendment 1, the neutral label "AV1 view").
   * It defines *client cache* as "decoded and checked, one file per series kept by a store worker" (newer: D4,
     coded, a file a frame, in the downloader).
   * It defines *view*: `page` "the default".
3. **No slice skipped against stride.**
   * `asking` #2 (IHE "shall not skip slices") answers no skipping, and the accepted ADR
     `stride-is-bandwidth-conservation.md` still reads "accepted" on eval-release.
   * The owner's 11-30 20:35 word: "stride or similar later, keep it simple for now".
   * Newer: the owner's, but it leaves stride open where the page closed it.
4. **"No low-resolution preview"** (settled, `CO` §How; 11-10) against FIT as a release setting and the owner's
   leaning that a screen-fitting level is "the ideal preview" (Amendment 2; `CO` §Resume). Contradiction 2 is still
   the owner's.
5. **The cache page's items.** "Turn the cache on: no" and "evict the least recently opened series" (`cache` #4, #6,
   11-22). Newer: the owner's 11-30 "it has to be in" and Amendment 2(c) "no eviction from the device's store".
6. **Page view removal.** `view-target` #3 says "no, for now". Newer: Amendment 2, one view kept, the other removed
   by commit.
7. **Host networking.** `transport-stack` #4 keeps it "a proposal" until a check off the host. Newer: Amendment 2,
   "The deploy uses the host network", still unmeasured.
8. **The WebSocket fallback.** "A fallback only" (`transport-stack` #3), yet SIMPLIFY-AUDIT found it unreachable
   from any page. Newer: Amendment 2 makes it URL-selectable.
9. **The memory budget.** "Not asked: not the owner's" (`asking`, amendment 28). Yet it was asked as Q5 and
   answered in Amendment 2 (keep 256 MiB as the cost line, monitor finer). Newer: Amendment 2.
10. **Archive.** `repository` #2 says "the tags are the archive index". `unified-to-main` #4 and Amendment 1 say no
    archive tags (history pointers). Amendment 2 asks for a tag on the removed view's last commit. The general
    policy is open.
11. **"Every default chosen by measurement"** (`final-state` line) against 47 "none" rows. Resolved by row A's
    rewording (newer, 11-30).
12. **The two optimal-quality writers disagree above 10 bits** (code against code; SIMPLIFY-AUDIT, `defaults.md`).
13. **The cine clock.** The product's cine is a page timer; round 2 times the worker's own timer (SIMPLIFY-AUDIT,
    12-01).
14. **ARCHITECTURE §The product** says "what series that are not cine-like get is not stated yet". Newer:
    `non-cine-series` #1–#5, blanket yes.

### D.4 Claims with no (or partial) evidence

* **"The lowest server and network cost per reading session."** Bytes are measured. Server CPU below a DICOMweb
  retrieve is shown only on CLEAN `dbts_a1`, the retrieve side by theory.
* **"Start reading sooner than today's web viewers allow."** No comparison against another viewer appears in these
  decision pages *(inferred; not searched beyond them)*.
* **Ultrasound.** Every ultrasound timing or byte count is provisional. The only breast clips are lossy-sourced; the
  sound clips are non-breast and only now being used.
* **Phones.** One premium phone, one evening. The device class table is D, ×3.6–5.2 wide. Every per-class number
  rests on the device model, which missed the view's decode and the exact frame's latency (216.5 ms against 80–130
  predicted).
* **Premise 1** (the wire binds on target links): untested, and contradicted on the one phone over fast Wi-Fi.
* **Safari:** unmeasured on every row.
* **GPU paint exactness:** unmeasured; the check stops before the painter.
* **The reader** (scroll, dwell, claim): no reader data. "Behind first" rests on one volume and the exact series.
* **Unmeasured or assumed defaults.**
  * 256 MiB window: assumed.
  * G 8: none.
  * Q 8: interim, not shown visually lossless.
  * The worker's 52 ms first-picture guard: assumption.
  * `prefer-software`: "no reason recorded".
* **The cache on phones.** OPFS write rate and quota are unknown. Decoded frames are measured on a desktop container
  only, with synthetic frames. The phone's radio and battery saving is T.
* **The phone's +1.45 GiB** after worker loads: unexplained.
* **The demo aim, "no perceived latency on some wireless links".** The links are not characterized yet.
* **Host networking and the deploy's certificate.** WebTransport needs a secure page; the dev certificate lasts 10
  days. The box's domain and certificate are outside this session.

### D.5 Pending at read time (12-01 ~14:45 UTC), so this file may already be behind

* VIEW-DECISION and phone round 2 results.
* WINDOW-REFETCH-DIAGNOSIS and SYSTEM-FLOW: no status files.
* All RELEASE-* builds, CACHE-BUILD-MINIMAL, FIT-SWITCH, DEMO-METRICS, PREVIEW-PROTOCOL.
* PR 450: the owner's merge to `main`.
* Owner actions: the PCS note, the device-cloud trial, the dataset token, the 21 PR bodies.
