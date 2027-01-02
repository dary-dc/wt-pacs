# Client

Last verified 2026-12-22 (EXACT-PAUSES-PREDICT-FIX-REVIEW: ready to run, `ecc286040`, B1 and B2 closed, every moved number recomputed, no fix rows, [`findings`](../queue/EXACT-PAUSES-PREDICT-FIX-REVIEW/findings.md); EXACT-PAUSES-PREDICT-FIX: B1, B2, m1 to m3 corrected in place in the predictions at `ecc286040`, EXACT-PAUSES-FILL's brief cites it; EXACT-PAUSES-PREDICT-REVIEW: two blockers, DEEP18's bytes sent twice mis-derived and P with B's refill unpredicted, [`findings`](../queue/EXACT-PAUSES-PREDICT-REVIEW/findings.md); EXACT-PAUSES-PREDICT-FIX queued, EXACT-PAUSES-FILL waits on its review; EXACT-PAUSES-PREDICT: the exact-frame pause's per-cell predictions, [`EXACT-PAUSES-FILL/predictions.md`](../queue/EXACT-PAUSES-FILL/predictions.md) at `0a45b742e`, written before any run; EXACT-PAUSES-FILL owes the run, after EXACT-PAUSES-PREDICT-REVIEW), 2026-12-11 (KEEP-ARRIVALS-BUILD-REVIEW: PR 518 reviewed blind, no blocker; KEEP-WHAT-ARRIVES-FIX-REVIEW: B1, m1, n1-n4 closed, no blocker, m2 two uncorrected lines in §1; KEEP-WHAT-ARRIVES-FIX: the page corrected in place, B1, m1, n1-n4; KEEP-WHAT-ARRIVES-REVIEW: one blocker, a late frame re-requested is used, not dropped; fix row queued; KEEP-WHAT-ARRIVES: a frame of an ended run landing after the jump's ask is dropped and asked again, cache-plan path 3 open; MESSAGES-REVIEW-REVIEW: `claude/messages-review` §9 complete, its jump diagram and M5's readers wrong, fix row queued), 2026-12-09 (API-V0-D2-PROBE-REVIEW, API-V0-D1-REVIEW), 2026-12-08 (PHONE-KIT-FIX, PHONE-NEXT-VALUE-REVIEW, PHONE-NEXT-VALUE, V0-SIMPLIFY-SEARCH-CLIENT, PHONE-CARD-COMPLETE, PHONE-CARD-COMPLETE-REVIEW), 2026-12-07 (§Candidates and discarded), 2026-12-04 (LIST-ON-SCREEN-FIX-2-REVIEW, FRAME-COPY-REVIEW, LIST-ON-SCREEN-FIX-2, LIST-ON-SCREEN-FIX-REVIEW, LIST-ON-SCREEN-FIX, EXACT-LEVERS-FIX-2-REVIEW, EXACT-LEVERS-FIX-REVIEW, LIST-ON-SCREEN-REVIEW, LIST-ON-SCREEN, OPEN-FROM-LIST; 2026-12-03 EXACT-PATH-OPTIONS, VISIT-REPORT-FIX-REVIEW, VISIT-REPORT-REVIEW, FRAME-RING-REVIEW; §Open 2, SCROLL-UX, WINDOW-TWO-DESIGNS, WINDOW-V1-TAIL, LARGE-PREVIEW-THEORY, WINDOW-V1-READER and WINDOW-V1-GROUPS; 2026-12-02 WINDOW-V1-COMMIT; §Open 4, CACHE-INV-DIGEST, CACHE-INV-DECODED and CACHE-INV-QUOTA; §Open 6, WS-VS-WT-CELLS), 2026-10-29 (the design state); branches and PRs 2026-11-09; the double decode 2026-11-10.

## Goal

Improve the browser client (transport, decode, cache, paint, telemetry), which a future 2D viewer will sit on. Mobile
on lossy wireless; bit-exact; fill and latency both count.

## State now

* 2027-01-02 (LIST-ON-A-WEBSOCKET, [`page`](../queue/LIST-ON-A-WEBSOCKET/page.md), kernel v6.18 and the crates at Cargo.lock read, `claude/ordered-list-only` `eb9e5198e4`; a loopback check, bytes only): on the WebSocket nothing bounds the unsent bytes, the kernel holds up to `tcp_wmem[2]` (4 MiB; loopback 3.1–3.9 MB at every frame boundary), so a newest list waits up to ~1 s at 20 Mbit/s (derived); `TCP_NOTSENT_LOWAT` = 2 × L on each accepted socket bounds it to 2 × L + 64 KiB with the loop unchanged, W stays TCP's; WEBSOCKET-UNSENT-MARK and its review appended; adding it to today's product is the owner's.
* 2027-01-02 (LIST-W-CAUSE, [`page`](../queue/LIST-W-CAUSE/page.md), theory and the rows of ORDERED-LIST-ONLY-TRIAL at `382e57a91e`, quinn-proto 0.11.19 read, nothing run): what is ahead of a wanted frame is the network's bytes, at most min(C, W), plus the frame being written; quinn's BBR keeps C at 3.6–4 × R·m (measured), over 2 MiB at c55 and under it at c725, so 6 MiB costs one or two frames there; f140's +24/+27 ms is two frames more at twice the rate; PR 1108 brings C under every W but f140's (its model); predictions for LIST-W-ARMS in §5.
* 2027-01-02 (LIST-W-CAUSE-REVIEW, [`findings`](../queue/LIST-W-CAUSE-REVIEW/findings.md), blind, nothing run): holds, no blocker for LIST-W-ARMS; scripts and frames ahead recomputed, quinn 0.11.19 and the loop re-read; m1: §4's worst case for 2 MiB at f140 is 0.29 s (W sets the rate), not 0.15; m2–m6 minor.
* 2027-01-01 (RESTART-AFTER-IDLE-FIX-2-REVIEW, [`findings`](../queue/RESTART-AFTER-IDLE-FIX-2-REVIEW/findings.md), PR 1113 at `795ae3e815`, rerun 12 rounds r40 + 3 c725 interleaved): holds, no blocker; cap (2) overflows 26/48 against the parent's 20/48, not slow, the stop no earlier; CI green; m1–m4 minor. PR 1113 not to merge: closing it is the owner's.
* 2027-01-01 (RESTART-AFTER-IDLE-FIX-REVIEW, [`findings`](../queue/RESTART-AFTER-IDLE-FIX-REVIEW/findings.md), PR 1113 at `f506af5c27`, rerun 8 rounds r40 interleaved): the verdict holds (not ready); B1, the overflow after the idle is fewer, not gone (2/32 on the rerun); B2, CI red on `run.sh`'s paths; m1–m3 minor. RESTART-AFTER-IDLE-FIX-2 and its review appended.
* 2027-01-01 (RESEND-HOW-OFTEN-FIX-REVIEW, [`findings`](../queue/RESEND-HOW-OFTEN-FIX-REVIEW/findings.md), reading at `27eebeff2a`, nothing run): holds; B1 (C8) reached in the code and by the product's own test, m1–m4 closed, nothing else changed; n1 (five cases removable by four changes, not "four"), n2 (§5 does not place C8, C3, C4) wording minors. The page waits on the owner.
* 2027-01-01 (RESEND-HOW-OFTEN-FIX, [`page`](../queue/RESEND-HOW-OFTEN/page.md) corrected in place, reading at `27eebeff2a`, nothing run): B1 closed as C8, a failed exact frame pressed again, named in `resend`, not known how often, removable by the page; now eight cases, four removable, C1, C5, C7 left; m1–m4 closed. RESEND-HOW-OFTEN-FIX-REVIEW next.
* 2027-01-01 (RESEND-HOW-OFTEN-REVIEW, [`findings`](../queue/RESEND-HOW-OFTEN-REVIEW/findings.md), reading at `27eebeff2a`): fix rows; B1, the page misses a case (a failed exact frame pressed again is named in `resend`) and strikes it twice; m1–m4 minor; quotes and arithmetic hold. RESEND-HOW-OFTEN-FIX and its review next.
* 2027-01-01 (RESEND-HOW-OFTEN, [`page`](../queue/RESEND-HOW-OFTEN/page.md), reading at `claude/ordered-list-only` `27eebeff2a`, nothing run): `resend` names a frame only when this connection brought it and the device keeps no copy; seven cases, three removable by the page (a lost decoder's bytes, a failed write, no hasher); no repository series passes the 256 MiB memory copy, so it is routine only past 256 MiB coded without a store; field shares not known; two report fields proposed. RESEND-HOW-OFTEN-REVIEW next.
* 2026-12-31 (LIST-ON-A-LOSSY-UPLINK, [`page`](../queue/LIST-ON-A-LOSSY-UPLINK/page.md), theory and reading at `claude/ordered-list` `2b7c5af0da`, quiche `main` `55ace91a9`, quinn-proto 0.11.19; the kept rows replayed by `held.py`): as built. A lost list holds the later ones about one srtt (a PTO when nothing flows), as today's asks; at 1 % a flick's last list is held 7.9 / 12.1 / 18.2 % of the time on r40 / r150 / c725, felt as one whole 2 MB frame after 0.6 / 1.6 % of flicks; a stream per list ordered by its QUIC ID (no field) would leave about 1 %, kept, not built. LIST-ON-A-LOSSY-UPLINK-REVIEW (2026-12-31, [`findings`](../queue/LIST-ON-A-LOSSY-UPLINK-REVIEW/findings.md)): quotes, constants and `held.py` reproduce; one blocker, "the same wait as today" while flicks are held 4 to 12 times as often as today's asks (c725: 99 against 13 ms a flick at 1 %), not weighed against spec §9; Chromium decimates ACKs and lacks `waitUntilAvailable` (minors); LIST-ON-A-LOSSY-UPLINK-FIX (2026-12-31, the page in place, `held.py` rerun with Chromium's ACK decimation): flicks at 1 % held 7.9 / 12.7 / 18.2 %, felt after 0.7 / 1.8 % (today 0.16 / 0.26 %) and on c725 18 % late 0.55 s (today 4 %, 0.32 s); against spec §9 inside by the mean at 1 % (+5 / 13 / 86 ms a flick), outside by the tail and on c725 at 3 %; as built if the owner accepts, else the stream per list ordered by its ID (about 60 lines). LIST-ON-A-LOSSY-UPLINK-FIX-REVIEW (2026-12-31, [`findings`](../queue/LIST-ON-A-LOSSY-UPLINK-FIX-REVIEW/findings.md)): holds; B1, m1–m4 closed against quiche, Chromium, quinn-proto and wtransport, `held.py` reruns to its outputs, nothing else changed; three wording minors. The owner's choice stands: accept the slower tail, or the stream per list.
* 2026-12-31 (LIST-IN-THEORY, [`page`](../queue/LIST-IN-THEORY/page.md), theory and reading at `claude/release-v0` `8f4e57e668`, `claude/ordered-list` `2b7c5af0da`, quinn-proto 0.11.19): today's four asks are a request window, neither pacing nor flow control; the list beats them by about 3F ÷ R − m at a stop the reader outran, loses (F/2 + L) ÷ R against today's fill at a jump from rest, and loses where W binds (from 242 Mbit/s at 40 ms with 2 MiB); W 4 MiB under a short-queue controller, no fixed W under Cubic; three lines proposed for the spec. LIST-IN-THEORY-REVIEW (2026-12-31, [`findings`](../queue/LIST-IN-THEORY-REVIEW/findings.md)): arithmetic and sources hold; two blockers, the verdict weighs a gain against a loss on different gestures where spec §9 forbids any slower gesture, and W's 4 MiB is not derived (today's 10 MB costs no more memory); LIST-IN-THEORY-FIX (2026-12-31, same page, in place): by theory the design fails spec §9 on the jump from rest while the window fills, by (F/2 + L) ÷ R on every link, and the finish rule was costed against a baseline the theory corrects; keep finishing (amend §9) or let the newest list's first frame pass, the owner's; W derived from today's memory, 10 MB, as fast as today on every link, its cost a Cubic queue as today's fill's; m1–m5 closed, `regions.py` rerun. LIST-IN-THEORY-FIX-REVIEW (2026-12-31, [`findings`](../queue/LIST-IN-THEORY-FIX-REVIEW/findings.md)): holds; B1, B2, m1–m5 closed, nothing else changed, `regions.py` rerun identical; M1: "as fast as today on every link" at 10 MB forgets L ÷ t_r (524 Mbit/s): at 1 000 Mbit/s, 10 to 50 ms the list's opening fill is 0.47–0.51 s against today's 0.25–0.33 s (derived); W = 10 MB stands.
* 2026-12-30 (WIDER-AND-WHOLE-WORTH, [`page`](../queue/WIDER-AND-WHOLE-WORTH/page.md), theory and reading at `claude/release-v0` `8f4e57e66`): every preset already keeps each decoded frame in the cache, so *wider* and *whole series* add only frames not yet seen, and only where n > W (`dbts_b1` alone among fixtures); options side by side for the owner. Reviewed 12-30 ([`findings`](../queue/WIDER-AND-WHOLE-WORTH-REVIEW/findings.md)): holds but for B1 (the one-way K option shown jump-free without its `cubic-restart` condition) and m1, m2; WIDER-AND-WHOLE-WORTH-FIX and its review owed.
* 2026-12-21 (PHONE-NETWORK-2026-12-21, `docs/queue/PHONE-NETWORK-2026-12-21.md`, data only): the 12-10 migration cell
  repeated on the phone (Chrome 159, the lab host, 8 rounds): every switch `died`, one re-dial each; the reader's longest
  wait to mobile data median 1 699 ms (12-10: 1 697), back to Wi-Fi 447 ms (12-10: 459). Three harness faults met and
  written there for every phone driver: `dev-server.py` without `--transport` rewrites `client/dev-transport.json`; a
  driver picking its tab by URL takes a frozen tab a failed try left; Chrome 159's first evaluate can find no context. The
  network-change arms' state, and the gaps found reading the tools against their protocols, are in §Open 0 (D/E and P in
  `native.md`).
* 2026-12-11 (KEEP-ARRIVALS-BUILD-REVIEW, `docs/queue/KEEP-ARRIVALS-BUILD-REVIEW.md`, code at `claude/keep-arrivals-build` `c71759784`, PR 518): reviewed blind, no blocker: the sessions hand an unowed frame to the fill's callback and `keepLate` keeps it only when the want names it; tests and the contract clause fail on their mutants, the reading's summaries reproduce byte for byte, the gate passes but the decoders' rebuild (no Docker daemon). M1: the timing rule's WORSE on LOSS window was overridden and the Result's reason ("never runs there") is wrong, though the rows show the slow mode with the path idle; m1 `keepLate`'s keep-part branch untested; m2 the lab's telemetry counts unowed frames as delivered; m3 `ask-order-during-fill.md` not corrected. Not merged: the brief names no merge.
* 2026-12-10 (KEEP-WHAT-ARRIVES-FIX-REVIEW, `docs/queue/KEEP-WHAT-ARRIVES-FIX-REVIEW.md`, code at `claude/release-v0` `62a084283`): the fix reviewed blind, no blocker: B1, m1 and n1-n4 closed, the review's probe and mutant reproduced; m2, minor: §1's fill-mode bullet and keep-part row still say "dropped" without a correction line under them. The fix loop ends.
* 2026-12-10 (KEEP-WHAT-ARRIVES-FIX, `docs/queue/KEEP-WHAT-ARRIVES.md`): corrected in place by the review, the old text kept: a late frame is dropped only if it lands before its re-request, after that it is used and the re-request's copy is dropped; keeping strays saves a crossing only inside that window (not measured); the cited test pins arrival, not the drop; 36 to 42 jumps, not 35.
* 2026-12-10 (KEEP-WHAT-ARRIVES-REVIEW, `docs/queue/KEEP-WHAT-ARRIVES-REVIEW.md`, at `claude/release-v0` `95c78e0e9`): the entry below holds in the main, but `frame-session.ts` `deliver` hands a frame by index to whatever owes it now, so a frame of the ended run landing after its re-request is used and the re-request's copy dropped (probe, *measured*); the drop and the proposed keep apply only to frames landing before their re-request, a share not measured. The cited test does not pin the drop (a mutant keeping the frame passes). Fix row KEEP-WHAT-ARRIVES-FIX queued.
* 2026-12-10 (KEEP-WHAT-ARRIVES, `docs/queue/KEEP-WHAT-ARRIVES.md`, read only at `claude/release-v0` `95c78e0e9`): a frame that left the want is kept (decoded in the store, coded in the cache) when it is an ask or lands before the jump's ask; a frame of the ended run landing after the ask is dropped (`downloader.js` `landed`, `frame-session.ts` `deliver`) and asked again if still wanted. That is `cache-plan.md` §11.1 path 3, handed to WINDOW-REFETCH-DIAGNOSIS and never closed; no document rejects keeping it. Keeping it coded is a small change (theory); not built.
* 2026-12-09 (API-V0-CANDIDATES-FIX-REVIEW, `docs/queue/API-V0-CANDIDATES-FIX-REVIEW.md`): the fix `3cd50677e` on `claude/api-v0-candidates` reviewed blind: H1's rejection holds; one blocker open, H2's `first` is taken by `decodeFirst` (the keep-ahead's decode part) though the page says it is free. Second round, so API-V0-CANDIDATES is blocked for the owner; the gather leaves it out until the owner's word.
* 2026-12-09 (API-V0-D2-PROBE-REVIEW, `docs/queue/API-V0-D2-PROBE-REVIEW.md`): `claude/api-v0-d2` at `deb80c254` reviewed blind,
  no blocker: each commit's claim re-run, the quick gate OK on the tip, the lab run reproduced; m1 `clock.js`'s `posted` source dead,
  m2 `close`'s page half untested (pre-existing), n1 ARCHITECTURE's `View.close`. The probe waits for the owner's V1 or V2.
* 2026-12-09 (API-V0-D1-REVIEW, `docs/queue/API-V0-D1-REVIEW.md`): `claude/api-v0-d1` at `88d9dcf9d` reviewed blind, no blocker:
  the merges' resolutions keep both probes' tests and their kept checks; the whole gate OK (decoders rebuilt). M1, pre-existing: no
  test that `View.dial` refuses an unstartable config before making its Worker (for API-V0-D3-CONFIG). Next: API-V0-GATHER-EARLY.
* 2026-12-08 (PHONE-KIT-FIX, `docs/queue/PHONE-KIT-FIX.md`): the kit's five sitting defects fixed on new branches, no pin moved:
  `claude/phone-kit-fix` (from `claude/us-element`: all five), `claude/phone-kit-fix-hardware-table` and `-cold-read` (the cookie).
  The collector's cookie is named by its port, `SameSite=Lax`, a day long (a page opened by `am start` and one after a force-stop
  served, a cross-site post still refused: Chromium headless, *measured*; the phone *theory*); the phone scripts' steps read
  `/dev/null`, so the Enter reaches its prompt; the kit closes only its own tabs and brings its page to the front. Each test failed
  before. The energy cell's refused pages and sitting 1's `cdp-cookie.mjs` workaround are what (a) replaces; PHONE-KIT-FIX-REVIEW next.
* 2026-12-08 (V0-SIMPLIFY-SEARCH-CLIENT, `docs/queue/V0-SIMPLIFY-SEARCH-CLIENT.md`): every `client/` file `claude/release-v0` changes
  read for deletions, a proposal: S1 the `copyBuffer: "kept"` switch (~55 lines), S2 the `pack: "loop"` switch (~5), S3 the strip
  line's inline bottom beaten by `!important` on a touch screen (~2), R7 the README's stale `--phones` paragraph. S1 and S2 each
  cost an unrun phone arm; the owner's, with goal 2.
* 2026-12-07 (SNAPPED-QUAD-REVIEW, `docs/queue/SNAPPED-QUAD-REVIEW.md`): the quad on whole pixels (`claude/snapped-quad` `7dbd22302`,
  PR 508 into `claude/paint-edge-row`) re-run blind, no blocker: cells, mutants and cost as claimed, SwiftShader only; the theory
  shown by probe (SwiftShader snaps vertices to 1/16 px; corners off that grid fail exact cells). The GPU run owed; the native
  painter has the same corners on the box (a row of its own if wanted).
* 2026-12-08 (PHONE-NEXT-VALUE-REVIEW, `docs/queue/PHONE-NEXT-VALUE-REVIEW.md`): no blocker; sitting 3's commands match `sitting2.sh`
  and `hwclip.py` at `fb73ee025`; E1 holds in the code, and `t=` on the arm URLs alone would not fix it (the page's own requests need
  the cookie, *theory*): PHONE-KIT-FIX (a) or the cookie per block.
* 2026-12-08 (PHONE-NEXT-VALUE, `docs/queue/PHONE-NEXT-VALUE.md`): every phone run left ranked by what a minute decides; the card's
  sitting 3 laid out (cell 5 on `uscine_crc2` and `-3`; C1–C3 left out, the owner keeps the Chrome flag off; *corrected* 12-08 by
  PHONE-NEXT-VALUE-REVIEW, *was* "C1–C3 with the owner's Chrome flag"). The energy cell cannot run as committed
  (its pages are refused after each force-stop and would read a tie): PHONE-KIT-FIX (a) or the cookie set per block first.
* 2026-12-08 (PHONE-CARD-COMPLETE-REVIEW, `docs/queue/PHONE-CARD-COMPLETE-REVIEW.md`): the completed card re-run blind from a fresh
  clone (`docs/phone-rows/raw/card-review-2026-12-08/`): no blocker for sitting 2; six should-fix findings for the card's next
  touch (the sitting-2 block's missing clip fetch, worktrees at tips not pins, `ffmpeg` absent from the tool check, the energy
  cell's review done, cell 12's mean reading not reproduced, cell 5's dry not green every attempt).
* 2026-12-08 (PHONE-CARD-COMPLETE, `docs/queue/PHONE-CARD-COMPLETE.md`): the run card completed in place before sitting 2: cells
  P, F, M, 5 with the software arm (one clip an invocation), 2 at G 8, GPU (WebGPU depth), C1-C3 naming each load's decoder, and 12
  (the window's sliding arm) at their reviewed commits (`claude/us-element` `fb73ee025`, `claude/hardware-table` `bff4f67a0`,
  `claude/window-size-trade` `72819d6cd`), each dry-run green there (`docs/phone-rows/raw/card-complete-2026-12-08/`). Four sittings:
  1 running now, 2 this evening (about 2 h 30 min to 2 h 50 min), 3 and 4 about 2 h and 3 h 15 min. Left out: the decoded store (not
  reviewed; about 28 h as registered) and the energy cell (its fix's review open). Owed: §4's sliding reading amended on
  `claude/window-size-trade` before sitting 4. Review next: PHONE-CARD-COMPLETE-REVIEW.
* 2026-12-07 (PHONE-ROUND-PREP): one run card for the next phone round, `docs/phone-rows/run-card-2026-12.md` (this branch):
  eleven cells in two sittings, about 5 h 30 min of the phone (*derived*); `time.mjs` and `lab/window-size/run.mjs` gained
  their phone path (`claude/preview-vs-preview` `adc5a28c2`, `claude/window-size-trade` `be75c3c01`), dry-run headless.
  Out of the round: migration and survival (a host), protocol B's P/F/M (the element probe), the decoded store, the window's
  sliding arm (not built). Reviewed 2026-12-07 (`docs/queue/PHONE-ROUND-PREP-REVIEW.md`): four blockers, the setup paths, cell 11 short of §4, cells 9-10's start reading over USB, the colour cells left off; not runnable until PHONE-ROUND-PREP-FIX and its review.
  Fixed 2026-12-07 (`docs/queue/PHONE-ROUND-PREP-FIX.md`): one folder with absolute paths, dry-run from a fresh clone; cell 11 reads
  its renderer by pid (PSS, RSS, after the scroll and after `about:blank`) and runs W 63 (`claude/window-size-trade` `c3f474c1d`);
  cells 9-10's start reading is the session's dial (`claude/preview-vs-preview` `4b0e8162a`, §13.6 amended); the colour cells
  C1-C3 placed with commands; about 6 h 30 min of the phone. Runnable once PHONE-ROUND-PREP-FIX-REVIEW finds no blocker.
  Fix reviewed 2026-12-07 (`docs/queue/PHONE-ROUND-PREP-FIX-REVIEW.md`): setup, cells 9-10 and the colour cells closed; two blockers left, cell 11's renderer chosen by a CPU time Android likely hides (theory from source) and cells 4-5's Python prerequisites; not runnable until PHONE-ROUND-PREP-FIX-2 and its review.
  Fixed again and reviewed 2026-12-07 (`docs/queue/PHONE-ROUND-PREP-FIX-2-REVIEW.md`): cell 11's renderer read through adb, a tie or a zero an error, and cells 4-5 on the lab's venv; the block, cells 4-5's first lines and cell 11 dry-run (with every CPU 0 too, every row an error); no blocker, three nits. Runnable: the phone round is the owner's.
* 2026-12-06 (DELETE-FILL-CANCEL-REVIEW, `docs/queue/DELETE-FILL-CANCEL-REVIEW.md`): the probe deleting `fill`, `cancel` and the
  generation holds as evidence (gate green, its two side jobs tested); three blockers to adoption (stale docs, one lab page, one
  test that lost its mutant) go to DELETE-FILL-CANCEL-FIX. Not merged; the owner decides.
* **On `main`:** one downloader worker owns the session; decoders (HTJ2K through OpenJPH-WASM, AV1 through WebCodecs
  or dav1d-WASM) hand pixels to the page in `SharedArrayBuffer`s; the page holds the frame map and posts paints to a
  WebGL paint worker; two product clients (TS and WASM transports). No cache.
* **On `claude/core` (#250, draft, folded 2026-10-30):** the **view worker** as `?view=worker` beside today's
  `?view=page`, which stays the default. The page sends intents (`show`, `setDisplay`, `play`/`pause`, `valueAt`)
  and hears `shown`, `progress`, `failed`. One view worker holds the **controller** (what to want, in what order;
  the cine clock), the **frame store** (memory → OPFS → downloader; the only module that talks to the downloader)
  and the **paint module** (WebGL2, the VOI table, the display state). The OPFS cache (`store.js`) sits behind
  `?writer=`, off by default.
* **Rules of the design:** a frame has two owners, the downloader (owed) and the store (held), and changes owner at
  the ack. A frame is painted before its cache write, and cache writes run off the view worker's thread. The want
  stays ordered down to the wire. A frame is (series, index, version), and the generation steps only on a series
  change. Credits bound unacked frames. Eviction happens only over the byte budget and only for written frames.
* **Measured findings (cloud containers, indicative only):** WebKit's worker clock is a 15 ms timer; V8 counts a
  shared buffer as 0 bytes, so a memory window bounds nothing; async OPFS on one packed file is ruled out.
  Runs that need a quiet owner machine or a phone are owed, with their commands in each result.
* 2026-12-04 (EXACT-LEVERS-FIX-2-REVIEW, `docs/queue/EXACT-LEVERS-FIX-2-REVIEW.md`): no blocker. Reading A's rule holds for every lever and every view-delay
  interval in the committed summaries (*measured*): as a cost, no lever shown ready; as Amendment 12's order, the pause and the 38 400 B start ready. The owner's
  question stands.
* 2026-12-04 (EXACT-LEVERS-FIX-REVIEW, `docs/queue/EXACT-LEVERS-FIX-REVIEW.md`): one blocker. The fix's numbers and bounds reproduce from the rows; under the
  reading where a view delay is a cost, the 38 400 B start on the short queue (view at least +145 [-185, +305] ms, *measured*) is not shown free, as the warm
  decode is not. EXACT-LEVERS-FIX-2 places it.
* 2026-12-04 (LIST-ON-SCREEN-FIX-2-REVIEW, `docs/queue/LIST-ON-SCREEN-FIX-2-REVIEW.md`): no blocker; the refusal by content holds under real `rsync -a`
  (probe `routes2.out`). Owed to the build: sums for every series read (level series included), `cksum`'s CRC in the node writer, the unattended restart stated.
* 2026-12-04 (LIST-ON-SCREEN-FIX-2, `docs/queue/LIST-ON-SCREEN.md` corrected in place): the start's refusal keyed on content, one `<id> <cksum>` line a
  series beside the rows, refused by id (dash probe `LIST-ON-SCREEN-FIX-2/named.out`); the refusal's callers named; one owner choice (the image's default
  folder: refuse, recommended, or commit its rows). Design only; LIST-ON-SCREEN-FIX-2-REVIEW due.
* 2026-12-04 (LIST-ON-SCREEN-FIX-REVIEW, `docs/queue/LIST-ON-SCREEN-FIX-REVIEW.md`): one blocker. The writer's place and the links hold; the start's
  check by file time lets a series copied in by `rsync -a` be served unlisted (probe). LIST-ON-SCREEN-FIX-2 keys it on content; design only.
* 2026-12-04 (LIST-ON-SCREEN-FIX, `docs/queue/LIST-ON-SCREEN.md` corrected in place): the rows' file is written by one node step over the served folder (id rule,
  pair check, no `port`); the page adds the port; `series-root.sh` refuses to start on a missing or older file. One limit, 10 000 rows. Design only; LIST-ON-SCREEN-FIX-REVIEW due.
* 2026-12-04 (LIST-ON-SCREEN-REVIEW, `docs/queue/LIST-ON-SCREEN-REVIEW.md`): one blocker. The rows' file stands (the real `rowsOf` rows 18 to 26 B gz a row at
  1 000, *derived*); its writer does not: the ingest cannot know R3's port, and a series added to the served folder by another route would be served and not listed.
  LIST-ON-SCREEN-FIX places it.
* 2026-12-04 (LIST-ON-SCREEN, `docs/queue/LIST-ON-SCREEN.md`): the list reads every series' metadata, frame digests included, to draw four columns.
  Describing only the rows on screen cannot group, order or search (theory). Recommended: `index.json` carries the rows, written where the pairs are
  checked; one file, 31 to 98 B gz a row (*derived*, synthetic); the study index (`docs/adr/study-index.md`, proposed) past about 10 000 rows. Nothing built.
* 2026-12-04 (OPEN-FROM-LIST, `docs/queue/OPEN-FROM-LIST.md`): a click from the list waits for the page, then the metadata and transport file
  side by side, then the dial: 5.1–5.5 R to frame 0's first byte on a second visit (*derived*). Recommended (theory): the link carries the dial's few fields,
  own-host dial, metadata beside the dial, −1 R every open; viewer code fetched while the list shows (first visit only); the list paged from an index.
  One page and prerender not now. A cell is pre-registered, not run. Found: `index.html`'s static preloads fetch `SERIES`'s files under `?series=<id>`.
* 2026-12-03 (VISIT-REPORT-REVIEW, `docs/queue/VISIT-REPORT-REVIEW.md`): PR 483's visit report reviewed, privacy first. On the device it holds:
  nothing leaves unchosen, error codes and the device's kind only, no patient, study or person. One blocker at the receiver with `VISIT_REPORTS=1`:
  any origin can post any text, a control byte kept as six (16 000 B kept as 96 047, *measured*), about 8.3 GB a day at the host-wide cap (*derived*);
  VISIT-REPORT-FIX appended. Not merged.
* 2026-12-03 (VISIT-REPORT-FIX-REVIEW, `docs/queue/VISIT-REPORT-FIX-REVIEW.md`): PR 483's receiver re-reviewed blind at `d67b257dc`: **B1 closed, no
  blocker**. Over HTTP/1.1 and TLS with h2 (nginx 1.24): 413 over 4 KiB, 403 for a foreign or opaque `Origin`, control bytes not kept; 150 posts
  from new addresses over 144 s, 45 kept (30 burst + 6 a minute, *measured*); about 71 MB a day stands. N5 to N9 (a trailing LF passes, a junk-shaped
  body stops the README's `jq` read, the cron cap's peak, real reports starved by junk) are not blockers. Not merged.
* 2026-12-03 (FRAME-RING-REVIEW, `docs/queue/FRAME-RING-REVIEW.md`): the slots on `claude/frame-ring` reviewed blind, two blockers,
  both in the page: from the sixth slot lost with a decoder the view stalls instead of shrinking its window (reproduced in node), and the
  decoders still allocate a staging buffer per frame. No paint after reuse, no double free found. Unmerged, as the row advised.
* Since 2026-10-30: #289 (a second fold, 15 sources), #299 (a frame decoded twice, fixed), #302 (a repaint before the
  frame is held no longer stops painting), #303 (one-pass AV1 merge ported); none merged into `core`.
* 2026-11-10 (queue row DOUBLE-DECODE): #299's double decode **is reached by the default `?view=page`**. The page view
  fills the series and asks a missing frame on a step (`client/viewer/viewer.js` → `client/view/controller.js`
  `show` → `client/transport/consumer.js` `requestExactFrame` → `client/transport/downloader.js` `askFor` → `ask`);
  a frame the run has on the wire then lands on the run and on its ask, and `arrived` dispatches it twice. The
  `want`/`serveWant` path #299 tested is `?view=worker` only. Test and fix (#299's check) on
  `claude/double-decode-check`; how often it happens is not measured.

## Candidates and discarded: paths, previews, the swap and the cache (2026-12-07)

Kept current in place: a row that moves a candidate corrects its line here. Reviewed 2026-12-07 ([CANDIDATES-STATE-REVIEW](../queue/CANDIDATES-STATE-REVIEW.md)); *The coded cache in OPFS* and the exact path's ratio corrected in place the same day ([CANDIDATES-STATE-FIX](../queue/CANDIDATES-STATE-FIX.md)), the fix re-reviewed with no blocker ([-FIX-REVIEW](../queue/CANDIDATES-STATE-FIX-REVIEW.md)). One line of why and the evidence each; labels as
the rows': *source*, *measured* (headless and cloud unless a phone is named), *derived*, *theory*. The view's forms and decoders,
the ultrasound decode and draw paths (W, A, C, D) included, are [`codecs.md`](codecs.md)'s table.

**In consideration**

| candidate | where it stands | evidence |
| --- | --- | --- |
| **V, the AV1 view as the first picture**, everywhere | today's default; no link rule; the view stays first on phones (*theory*, this scope) | `claude/preview-vs-preview:docs/client/evidence/preview-vs-preview.md` §13.5; [PREVIEW-BY-LINK](../queue/PREVIEW-BY-LINK.md), [-FIX](../queue/PREVIEW-BY-LINK-FIX.md) |
| **R, the HTJ2K level** (half size, exact at that size) where the frame is at least twice the screen | kept: wins the fill only above about 100 Mbit/s of one session's goodput on frames twice the screen, with software view decode; a hardware view decoder ends it (*theory*); on a phone only `dbts_b1` of the fixtures. Removal needs the view to win on every targeted aspect, decode time included, and to say what tiles and zoom would need back (the owner, Amendment 24); re-compared after the phone round | `preview-vs-preview.md` §12, §14; [PREVIEW-MODEL-GENERAL](../queue/PREVIEW-MODEL-GENERAL.md), [-FIX](../queue/PREVIEW-MODEL-GENERAL-FIX.md), [PREVIEW-RUN](../queue/PREVIEW-RUN.md) |
| **Tiles and levels beyond the preview** (large matrices, zoom into a region) | the owner's idea, theory under way: TILES-REUSE | [TILES-REUSE](../queue/TILES-REUSE.md) |
| **The swap of a frame asked exact** (Amendment 13: one picture a frame, the exact frame takes the view's place in the store) | holds on every path but the element's A, which changes it while playing | `claude/us-element:docs/design/us-element-exact.md` §2, §5 |
| **A zoom that fetches the exact frame** | open for the owner: today only the *Lossless* press asks it, so a zoom shows the view at full size, and the view's Q is judged there | [NOISE-Q-PREVIEW](../queue/NOISE-Q-PREVIEW.md) item 5 |
| **The exact path: two downloaders (A) against one session with the exact frame first (C)** | two stay for now; C has the lower floor (x0.15-0.49 of A's during the view's download, x0.33-0.91 at rest, *derived*; corrected 2026-12-07: it joined the two as x0.15-0.91) at the price of a wire change; a fair race decides | [EXACT-PATH-OPTIONS](../queue/EXACT-PATH-OPTIONS.md), its `page.md` |
| **The window's budget**: `deviceMemory` x 128 MiB, 256 MiB to 1 GiB | provisional rule (*theory*); half today's 256 MB would make 4-7-slice steps back wait a decode (*derived*); the phone cell decides | `claude/window-size-trade:docs/client/evidence/window-size.md`; [WINDOW-SIZE-TRADE](../queue/WINDOW-SIZE-TRADE.md), [-FIX](../queue/WINDOW-SIZE-TRADE-FIX.md) |
| **The coded cache in OPFS** (a file a frame) | stands: coded is the one shape a phone keeps up with, since it writes 127 MB/s (*measured*, one phone) against the ~358 MB/s of decoded frames its decoders make (*derived*); no cold read of a coded frame measured (corrected 2026-12-07: it read "reads pay cold at 26 ms against 97 ms of view decode", a decoded frame's read against its re-decode, another run, not interleaved, which is the decoded store's evidence below) | `claude/cache-cold-read:docs/client/evidence/cache-options.md` §7.4; [CACHE-COLD-READ](../queue/CACHE-COLD-READ.md) |
| **A store of decoded view frames** | not worth a build now (*theory*, provisional); the view only (37x its coded bytes at Q 8); a decoded `dbts_b1` frame reads cold in 26 ms against a 97 ms re-decode (*measured*, one cloud host, the decode another run, not interleaved), but a phone cannot write them as fast as it decodes them; its phone cell (§8.6) decides | `cache-options.md` §7, §8; [DECODED-CACHE-WORTH](../queue/DECODED-CACHE-WORTH.md), [DECODED-CACHE-PROTOCOL-2](../queue/DECODED-CACHE-PROTOCOL-2.md) |
| **Stopping a group's decode once the asked frames are out** | found, not built: 26 (G 8) and 70 (G 16) decodes spared in a headless count; low priority (the owner, 2026-12-07): it saves work only when the reader leaves the group, while a scroll, the likelier movement (*inferred*), wants the group finished, as today | `claude/revisit-cost:docs/client/evidence/revisit-cost.md` §4; [DECODER-STATE-REUSE](../queue/DECODER-STATE-REUSE.md) |
| **Transferred frames against `pixels: "shared"`** | the owner's: transferred fail cell T's rule at 4x on `dbts_b1`'s fill (about 4-6 %, *measured*, one container) | [CLIENT-CALLS-T-FIX](../queue/CLIENT-CALLS-T-FIX.md) |
| **The native pack** (the decoder's copy a row at a time) | adopted 2026-12-05 by the standing rule: D / A 0.48-0.56 a frame, memory within 64 MiB (*measured*, one host); the phone cell open | `claude/frame-copy:docs/client/evidence/copying-a-frame-out-of-the-decoder.md`; [FRAME-PACK-DEFAULT](../queue/FRAME-PACK-DEFAULT.md) |

**Discarded or parked**

| candidate | why | evidence |
| --- | --- | --- |
| A first picture chosen by the link read at the start | nothing a phone's page can read at the start decides it: WebTransport's `getStats` (Chromium 160 on) cannot give the receive rate at the start ([WT-STATS-ENGINES](../queue/WT-STATS-ENGINES.md)), `downlink` capped at 10 Mbit/s against a 97-175 Mbit/s crossover (*source*, *derived*) | `preview-vs-preview.md` §13.3, §13.5; [PREVIEW-BY-LINK](../queue/PREVIEW-BY-LINK.md), [-FIX](../queue/PREVIEW-BY-LINK-FIX.md) |
| R chosen by geometry alone | wrong on every slow link: about 0.7 s (LTE) and 8 s (LOSS) slower than the view (*derived*) | the same, item 4 |
| A server-side link probe | **not queued**; reopened only if a model shows a larger gain than PREVIEW-MODEL-GENERAL's | `coordination.md` §Resume 2026-12-07 |
| The HTJ2K resolution preview for ultrasound | its frames are smaller than the screen (the owner, 2026-12-06) | `docs/queue-2026-11-30.md` Amendment 24 |
| S, a lower level stretched to the screen | a picture below the screen's resolution, 5.4 dB under R (*measured*); the rule is "never stretched" (Amendment 3); its speed never timed | `preview-vs-preview.md` §6, §12 |
| The quarter size: a reduced-resolution AV1 base or preview | "a preview, if any, is the small full-size stream only" (the owner, 2026-11-06); the level path R above is the only reduced picture kept, exact at its size | [`codecs.md`](codecs.md) §Decisions 2026-11-06 |
| The kept copy buffer (B) | fails the memory line: 160 to 562 MiB of `malloc` in a 90 s cine, returned only by a forced collection (*measured*, one host) | `copying-a-frame-out-of-the-decoder.md`; [FRAME-COPY](../queue/FRAME-COPY.md) |
| The fixed slots (`claude/frame-ring`) | measured no better than handed-over frames; not worth another look on FRAME-COPY's evidence; FRAME-RING-FIX held | [FRAME-RING-REVIEW](../queue/FRAME-RING-REVIEW.md), [FRAME-COPY](../queue/FRAME-COPY.md) |
| The SIMD pack | **parked** (the owner, Amendment 24); see [`codecs.md`](codecs.md) | |
| The exact path's B (one worker, two sessions) | still two QUIC connections, so A's wire; the pause needs no second worker | [EXACT-PATH-OPTIONS](../queue/EXACT-PATH-OPTIONS.md) item 1 |
| Decoded frames handed back to a decoder | no API takes them; see [`codecs.md`](codecs.md) | [DECODER-STATE-REUSE](../queue/DECODER-STATE-REUSE.md) |

## Open (ordered)

0. **The phone's network-change arms** (2026-12-21; run locally on the owner's phone, data only; each from its branch at the
   reviewed commit, by its written protocol, the review's minors read first; a gap is reported to the coordinating
   session, not patched; rows under `docs/phone-rows/raw/<date>/`, no host names, addresses or serials). Each arm's tools
   were read against its protocol on 2026-12-21 23:52 UTC (*source*; nothing run); two rows said "ready" and are not:

   | arm | protocol | tools (branch, commit, PR) | state 2026-12-21 23:52 UTC |
   | --- | --- | --- | --- |
   | viewer cells on both hosts (T/D/J-style; where each host saturates) | the driver's README | `claude/phone-viewer-driver` `a684cfa5a` (PR 591): `lab/phone/viewer_cells.py` | ready; cellular, Wi-Fi off |
   | C, HTTP/3 fetch | `claude/h3-outage:docs/transport/evidence/h3-fetch.md` §The rule for the phone's cells with S | `claude/h3-phone-cell` `8e88798cf` (PR 586; reviewed at `5ef59f0dc`, then one line-doc commit) | tools ready; **the owner's decision first** (H3-PHONE-CELL-BUILD-REVIEW M1): stock nginx refuses Chromium's move (*source*), so S is expected to read `died` at every switch; run it as written, or not |
   | 1, 2, 3, 4 (B is 1's `change=redial`) | `claude/network-change-theory:docs/transport/evidence/network-change.md` §7 at `059adb62b` (PR 576; its review, no blocker, closes 3's M1) | `claude/phone-split-driver` `c31d7bc7e` (PR 590; reviewed, no blocker): `lab/session-survival/switches.py` with `lab/devices/phone_net.py` | **not ready**, the three gaps below |

   **Held (2026-12-22): no phone cell runs alone.** They wait for one complete sitting; its list, and the rows that close the
   gaps below, are in `docs/queue-measure-2026-12-22.md` §The phone: one sitting.

   **Gaps for 1 to 4**, §7's own conditions, for the coordinating session:
   (a) §7 times each switch from the page's ready, with an offset a round, "or the reading cell does not run";
   `switches.py` at `c31d7bc7e` times from finding the tab (`one_round`, `opened`) with one `--switch` list for every round.
   (b) §7 wants an advocate for each of `change=redial`, `change=recycle` and `follow=failure` before any round; no row or
   status file of one was found on this branch. This holds the fill cell (4) too, whose second arm is `change=redial`.
   (c) SPLIT-RUN-PROTOCOL-FIX-2-REVIEW m1: the page's build is unnamed, and PR 590's branch lacks PR 583's re-dial budget
   fix `56f32614f`, so `R` could lose to its build.

   What cost tries on 2026-12-21 (`docs/queue/PHONE-NETWORK-2026-12-21.md`): `dev-server.py` without `--transport` rewrites
   `client/dev-transport.json`; a driver that picks its tab by URL takes a frozen tab a failed try left; Chrome 159's first
   evaluate may find no context. The 12-10 card's T, D, J need a server origin override and are not run without the
   owner's word.
1. The reviewed path of `core` into `main` ([`coordination.md`](coordination.md) §Open 2), carrying the demo work
   ([`optimal-quality.md`](optimal-quality.md)).
2. The cache arm in the view worker, with credits and eviction; the cine clock picking the frame by elapsed time;
   the remaining asking patterns (`docs/adr/frame-path.md` §Target; asking policy #298, proposed).
   2026-12-02 (WINDOW-V1-COMMIT, `docs/queue/WINDOW-V1-COMMIT/answer.md`, theory on the repository's rows): an ask
   waits behind the bytes written to quinn before it (the shared stream: up to 6 MiB; window v0's keep part: one group,
   J1's +1.46 s LTE, +5.5 s LOSS) and the link's queue (~0 on LTE and LOSS, up to 0.8 s behind deep FIFOs). Ranked:
   the ask's stream rank with a run an ask does not end (ask > decode part > keep part, a wire change), a send cap
   following cwnd, a smaller keep run, a paced keep part, the ended run. Asks first's slower fill after a jump at
   18 Mbit/s fits the client re-asking ~1.9 overtaken frames (0.88 MB, 0.39 s against +0.40 s measured; not shown).
   2026-12-03 (WINDOW-V1-GROUPS, `docs/queue/WINDOW-V1-GROUPS/answer.md`): the view at G 1 costs x1.012 median
   (x0.999-1.068) over fifteen DBT volumes at Q 8, x1.58-2.09 at Q 24, x1.96-2.10 on sound ultrasound cines (measured,
   bytes); recommended for WINDOW-V1-DESIGN: DBT views at G 1, clips kept in groups, so the group code stays.
   2026-12-03 (WINDOW-V1-KEPT-READ, `docs/queue/WINDOW-V1-KEPT-READ/answer.md`, measured, J2 on LTE, one cloud host):
   a frame read back from the cache is in hand in 9 ms (OPFS), but the whole window is read at once and three
   decoders decode three groups together, so the jumped group decodes at half speed (`dbts_c1`: V x1.48 of P); the
   reader's group decoded alone first, a lab lever, x0.67. On `dbts_b1` the keep part's G·T bound (G decoder-paced,
   ~11 Mbit/s derived) held frames 0-39 only, so §12.14's J2 there read nothing from the cache.
   2026-12-03 (WINDOW-V1-READER, `docs/queue/WINDOW-V1-READER/answer.md`, sources and a fluid model, nothing run):
   DBT readers scroll ~9.4 slices/s (derived from 3.8 slices a 405 ms fixation), CT 6, bursts 25-30, two passes; §12.6's
   scroll cell ran at 3.3. Today's window dries on `dbts_b1`'s view above ~6 slices/s on LTE 22 and LOSS 20 (D), first
   pass only (the cache serves turns). Judging cells R1-R5 at 6-25 slices/s with passes and bursts; far jump a guard;
   T = 10 s becomes ~30 s, a reader's time on a DBT volume.
   2026-12-03 (LARGE-PREVIEW-THEORY, `docs/queue/LARGE-PREVIEW-THEORY/notes.md`, theory and arithmetic, nothing run):
   a multi-gigabyte series' preview of the whole is the window's keep part reaching the end (share x B <= G x T), no
   second mechanism; the largest open DBT volume codes to ~182 MB (D), so multi-gigabyte means a study or a long clip.
   R where it applies and G meets bursts (~116 Mbit/s on `dbts_b1`'s frames, D); V below; on 13.6 Mpx frames the
   phone's V decode (~13 slices/s, theory) misses bursts. R's rest should follow the reader on a series too large to
   fill (4 GB: 2.9 GB fetched unlooked as built, D). Owner, later: that, a reach cap on the keep part, the fixtures.
   2026-12-03 (WINDOW-V1-TAIL, `docs/queue/WINDOW-V1-TAIL/answer.md`, theory and arithmetic, nothing run): a turn needs
   ⌈v (L + δ)⌉ decoded frames behind; under O1 (d) the reader is held at R = N ÷ L, so at most N (1 + k): 6 with three
   decoders and the queue following the want, 9 with today's backlog. Recommended for §13.3: min(2 N, ⌊(W − 1) ÷ 2⌋)
   behind (6 on `dbts_b1`, 4 on `dbts_b_max`), not ⌈0.3 W⌉ (a 110 ms turn on `dbts_b_max` at 9.4 slices/s, phone,
   decode assumed) and not by pace; G 8 past W needs ~8.5 L behind, which no share covers.
   2026-12-03 (SCROLL-UX, `docs/queue/SCROLL-UX/page.md`, sources and a model, nothing run): a hand faster than the
   pictures. Four promises (the number is the picture; every slice at a reading pace; at a stop, there; the picture moves
   with the hand); on the phone from the cache every candidate paints alike at a reading pace and in a burst (derived).
   Recommended: every slice, held, at every speed (O1 (d)); its other side, a flick covers half its ground on the phone
   (derived); the fallback if held flicks feel sticky: `close` above ~30 a second (assumed), departing from IHE's DBT rule.
   2026-12-03 (WINDOW-TWO-DESIGNS, `docs/queue/WINDOW-TWO-DESIGNS/page.md`, a reading, nothing run): `docs/design/window.md`
   and WINDOW-BLIND-DESIGN agree on the whole series kept coded on the device, a few frames decoded, a 30 s cap, every
   slice shown. They differ on the jump guard: ranked streams (a wire change, PR 473's try failed) against the measured
   send cap; recommended: J1 re-run with `--send-window-follows-cwnd --fill-resumes-after-asks` first. The page's "1.2 s
   from the open" is from the opening window held; from the open 4.1 s, and ~4 s of looking removes it (D).
   2026-12-03 (EXACT-PATH-OPTIONS, `docs/queue/EXACT-PATH-OPTIONS/page.md`, theory only): the exact frame's own session (A) against one
   worker with two sessions (B, dropped: the same wire) and one session with the exact frame ranked first (C). C's floor is lower
   during a download (x0.15-0.49 of A's, derived) and on far links at rest, by riding the view's grown window instead of slow start;
   it is a wire and server change. A kept for the next release; a stage-by-stage protocol decides A at its best against C.
3. Not scheduled (§Target's open table): misses fragmented into one-frame runs; several viewports on one WebGL2
   context; AV1 groups and previews in the store; a read-back that throws; phones' decoder count.
4. The owner's calls: a series without digests (store `unchecked`, or decode again); exactness after a mismatch
   (block, mark or reveal); the cache's retention policy.
   2026-12-02 (CACHE-INV-DIGEST, `docs/queue/CACHE-INV-DIGEST.md`, theory): a kept view frame is guarded only at rest on
   the device; the ingest's coded-bytes digest would guard it from the ingest on, at no extra client hash. Later.
   2026-12-02 (CACHE-INV-DECODED, `docs/queue/CACHE-INV-DECODED.md`): decoded frames pay only where the store writes
   faster than the decoders make them and reads faster than a re-decode. The phone writes 127 MB/s against ~358 needed
   (**measured**, cell S), 40 of 50 behind; the cloud host keeps up. Coded only stays; decoded waits for a cold read.
   2026-12-06 (CACHE-COLD-READ on `claude/cache-cold-read`, reviewed by CACHE-COLD-READ-REVIEW, no blocker, rerun agreeing):
   the cold read is ~26-28 ms a 17 MB frame against ~97 ms a view re-decode on a cloud host; coded only stands (the phone's writes).
   2026-12-02 (CACHE-INV-QUOTA, `docs/queue/CACHE-INV-QUOTA.md`): no eviction and no `persist()`; at the quota a series
   goes to memory and reads back exact (**measured**, Chromium, forced quota); the store is bounded today by one series
   an address. Keyed by series, it fills in days: then least-recently-opened eviction and the owner's `persist()` call.
   2026-12-05 (PR450-OPEN-POINTS, `docs/queue/PR450-OPEN-POINTS.md`): the revisit past the memory window (15 of `dbts_b1`'s 50
   frames) re-decodes, untimed on a phone (REVISIT-COST); writes held until quiet re-timed on today's client (HELD-WRITES).
5. The WebGL painter proved on a real GPU.
6. The carrier on fast stable links (2026-12-02, row QUIC-TCP-SOURCES, theory from sources): a WebSocket may match
   WebTransport there and beat it only where the browser's QUIC receive binds (~500-600 Mbit/s on desktops, unknown on
   a phone). **Measured 2026-12-02, row WS-VS-WT-CELLS** (`docs/queue/WS-VS-WT-CELLS.md` on `claude/work-ledger`):
   on the packet-layer relay, Cubic on both, `dbts_b1-q8-g8`, the WebSocket ties WebTransport on CLEAN (90 Mbit/s:
   fill, scroll) and to the first picture on LOSS (20 Mbit/s, 1 %); the rest is not conclusive at n = 11. A cloud host
   and a userspace relay, no phone, nothing above 90 Mbit/s: later real-link runs decide, not this.
7. From the PCS contract: `sf.jxl` needs a JPEG XL decoder unless the PACS transcodes; G > 1 for AV1 cine is asked
   of the PCS team ([`codecs.md`](codecs.md)).
8. The decoder copy (2026-12-06, Amendment 24): the faster pack is adopted (FRAME-PACK-DEFAULT); its WASM SIMD form is parked.
   What the browser-drawn paths keep and lose against our painter, and the copies and memory a frame on the phone:
   BROWSER-DRAWN, then US-PROTOCOL-COPIES ([`../queue-2026-11-30.md`](../queue-2026-11-30.md) Amendment 24).

## Decisions (the owner's)

* 2026-12-06: no HTJ2K resolution preview for ultrasound; breast ultrasound and DBT each need a preview and the lossless
  series; the HTJ2K level path is removed only if the view wins on every targeted aspect, decode time included (Amendment 24).
* 2026-10-10: an OPFS cache for both web clients, no re-decoding. 2026-10-16: two product clients (TS and WASM).
* 2026-10-23: client telemetry is for production too, sampled.
* 2026-10-28: the view worker is the next target; frames never return to the main thread; VOI is part of paint
  ("paint module"); paint first, then the cache write; the store never decides a paint; the store, not the
  controller, asks the downloader.
* 2026-10-29: the revision taking the red-team review's fixes (ordered want, versioned frames, credits, writes off
  thread, one `failed {scope, reason}`, eviction only over budget).

## Pointers

`client/`, `client/README.md`, `docs/ARCHITECTURE.md`, `docs/CLIENTS.md`, `docs/WIRE.md`, `docs/decode/`;
`docs/adr/frame-path.md` (§Target: the view worker, §The core, assembled on `claude/core`);
`claude/core:client/view/`, `claude/core:lab/opfs-arms/`; PRs #250, #289, #299, #302, #303, #298.
