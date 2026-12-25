# What stays: every place the release keeps more than one way, or a thing nobody uses

*A living list (WHAT-STAYS-LIST, 2026-12-25), at the owner's word, 12-25: "Sometimes severals paths are wanted, but
generally, except it's a product decision, only one remains. I would propose to move to a pending or todo whenever
something like that is found, because it might be product decision too to decide what stays."*

**How to use it.** Each line ends **Yours to decide** (with a recommendation) or **Already decided** (with your words and
where). Answer by number ("3: remove", "15: keep"); a line you answer moves to its fix row and leaves this list. A row that
finds a new second way adds a line here, in the same form, instead of leaving it in its own page. Nothing here was removed
or run.

**Checked against** `claude/release-v0` with PR 854 in: `claude/release-gather-7` at `7a6c9b467`, which contains the release's
tip (the merge is a fast-forward), read by `git grep` on 2026-12-25 07:00–07:40 UTC. **Sources:** the census of 54 waiting
findings (`docs/queue/CODE-THE-PRODUCT-RUNS/findings-census.md`, this branch), `docs/what-the-product-runs.md`
(`claude/code-the-product-runs`, PR 858, open), `docs/paths-inventory.md` (rows C, S, D, B; in the release),
`docs/app/decision.md` §7 (`claude/native-transport-decision`, PR 823, open), the briefs of SIMPLIFY-NOW, LAB-FLAGS-OWNED
and UNCALLED-CODE (`docs/queue-measure-2026-12-22.md`), `docs/queue/TO-DECIDE-12-24.md`, `docs/lines/coordination.md`.
**Purposes** come from those documents and from the code's own pointer lines; the history of this tree is joined at a
2026-11-20 merge (`4a2b4277f`), so `git log -S` names no earlier commit, and the dates below are the documents'.
"Used by today" is a search of `client/ server/ common/ deploy/ scripts/ .github/ lab/` at that commit, not a run, except
where *measured* names `docs/what-the-product-runs.md`'s two visits (synthetic series, one container, headless Chromium,
every read a page-cache hit).

**Order:** what a reader could notice first (§A), then what changes the transfer a reader waits on (§B), the client's code
nobody calls (§C), the operator's deploy (§D), the build and the lab's place in it (§E), and last the second ways you have
already chosen to keep (§F).

## A. What a reader could see

**1. Three deliveries, `?delivery=view|exact|level`** (`client/viewer/pair.js` `DELIVERIES`). *For:* the AV1 view with
exact frames on request (the product), the exact HTJ2K frames whole, or an HTJ2K resolution preview first — the three
candidates compared side by side (`client/README.md` §Deliveries). *Used by:* `view` every reader; `exact`, `level` links and
the lab. *Lost without the two:* switching a link to compare. *Native:* the page stays the app's, so yes. *Options:* keep the
switch; keep `view` alone after the phone's comparison. **Already decided:** "The three delivery candidates, switchable
from the URL for testing" (you, `docs/queue-2026-11-30.md` Amendment 3; paths-inventory C6).

**2. Four data presets, `nearby` (default), `on-demand`, `wider`, `whole-series`** (`client/view/presets.js`). *For:* how
much the page fetches ahead, chosen on the page (`docs/client/evidence/ask-model.md` §14). One code path with two numbers.
The aliases `?fill=0`, `?window=v0` are gone (`2dbaf9fd7`, 12-22). **Already decided:** "`?window=v0` (keep-ahead) and
`?fill=0` (on demand) both stay switchable" (you, 2026-12-09, `docs/queue-client-2026-12-09.md`).

**3. Diagnostic views `?overlay=1` and `?strip=1`** (`client/viewer/viewer.js:31,33`, `strip.js`). *For:* a text overlay of
what the viewer is doing, and the window strip of which frames are held (`client/README.md`, the glossary, 12-03). Off
unless asked. *Used by:* `lab/net-client/exact.mjs`, `lab/proposals/*`, `lab/viewer/check-page.js`; no reader link sets
them. *Lost without them:* a support person asking a reader to add `?overlay=1` and read it back; the lab's checks would
move to the lab's levers. *Native:* the page's, so yes. *Options:* keep as a support tool; move behind the lab's levers
(`?overlay` refused unless the host serves `lab/viewer/levers.js`, as `?opts` is). *Recommended:* keep `?overlay=1` as the
one support view and move `?strip=1` to the lab (it needs its own module and has only lab users). **Decided, the owner, 12-25: both stay in the product** ("I use the strip a lot")
(paths-inventory C16: "candidate", never asked).

**4. Cross-origin isolation headers on the deployed page** (`deploy/nginx/wt-pacs.conf.template:28–30`). *For:* letting the
page use `SharedArrayBuffer`, which shared frame memory (item 6) and the lab's `wait` clock need. The client's guard that
required it was removed (`ad333f40f`, 12-22); the headers stayed. *Used by:* nothing the product runs
(`docs/client/evidence/isolation-need.md` §3, read). *Lost without them:* nothing a reader runs; *with* them a reader loses
embedding the viewer in another site's page and opening it from some links (that page's cases). *Native:* the app's page
needs none. *Options:* keep; drop (one block of the template, two checks in `deploy/`, a README paragraph). *Recommended:*
drop, unless item 6 brings shared frames back. **Yours to decide** ("The owner's: whether the deploy keeps the three
headers", isolation-need.md; put to you there, not on TO-DECIDE-12-24). *Added 12-25 (the coordinating session): without these headers Chrome refuses `measureUserAgentSpecificMemory`, so the visit report loses its tab-memory field (`client/viewer/telemetry.js:99` then gives null). The recommendation above did not count that; **decided, the owner, 12-25 17:20: they stay for now**; if the report stops needing them they may be left for development.*

**5. Two clocks for the cine: `timeout` and `posted`; `View.tick`, `View.cine`** (`client/view/clock.js:13,21`, `view.js`,
`view-worker.js`). *For:* `timeout` is the product's cine clock; `posted` and `tick` let something outside drive the frames,
and `cine()` returns each paint's log for the lab (`lab/viewer/levers.js` alone). The other three sources went 12-22
(`30f625017`). *Used by:* `posted`/`tick`: tests only; `cine()`: one lab file (*measured*: not run on either visit).
*Lost without them:* nothing a reader runs. *Native:* no. *Options:* remove `posted` and `tick`, one lab door for the rest
(`docs/design/api-v0.md` D2, 12-06, "V1, keep, minus `tick`"); keep for V2. *Recommended:* remove `posted` and `tick`.
**Yours to decide** (waiting 19 days on "the owner's V1 or V2", surface-census).

**6. Frame memory: a transferred buffer (default) or `pixels: "shared"`** (`client/decode/frame-buffer.js`, `decoder.js`).
*For:* `shared` was the old default, kept as a lab arm when transferred buffers replaced it (`a3a24708d`, 12-03, MEMORY-CHURN-
CLOUD). *Used by:* 7 `lab/` files, `decoder.test.mjs`. *Lost without it:* the comparison on a phone. *Native:* the page's.
*Options:* the phone sitting's cell M decides (pre-registered, not run); the loser goes. **Already decided** to settle by
that run (paths-inventory C9, the lab-only census §1: "keep until that run, then remove by its rule").

**7. Threaded decoders' hooks: dav1d's `threads` option and `mainScriptUrlOrBlob`** (`client/decode/av1-dav1d.js:15–16`,
`htj2k.js`, `client/contract/flip-glue.js`). *For:* the lab's multi-threaded decoder builds and the contract's flip check
load through them; the product loads single-threaded builds. *Used by:* `threads` by nothing (*measured*: never set);
`mainScriptUrlOrBlob` by two lab runs and the flip check. *Lost without them:* nothing a reader runs; the lab gets a loader
of its own. *Native:* the page's decoders, unchanged. *Options:* SIMPLIFY-NOW step 5 (built as a plan, held). *Recommended:*
do step 5. **Yours to decide** (SIMPLIFY-NOW, "held: the owner's yes to the removals"). The dav1d build variants
themselves stay (item 40).

**8. Viewer timing pieces the complexity page proposed to move out: the 100 ms progress throttle, the JS range pass, the
deferred GPU start.** *For:* the throttle sends progress to the page at most every 100 ms (`view-worker.js:11`); its "only
measured effect is a check flake" (COMPLEXITY-SUMMARY item 3, 12-22). The range pass and the deferred GPU start were not
found at this commit by a search for them (*not verified* present or gone). *Lost without the throttle:* more messages to
the page during a fill (*theory*: cost not measured). *Native:* the page's. *Options:* keep; remove after a timed
interleaved check of the fill (a behaviour change, so the queue's rule asks for one). *Recommended:* leave the throttle
until a fill timing row needs it; a row to check the other two first. **Yours to decide** (no row since LAB-OUT-OF-PRODUCT
left them: "product timing; this brief forbids behaviour changes").

## B. What changes the transfer a reader waits on

**9. Congestion controller, `--congestion bbr|cubic|cubic-restart|bbr-bound`** (`server/src/transport/tuning.rs`,
`restart.rs` 100 lines run-counted, `loss_bound.rs` 109). *For:* `bbr` is the default (`docs/defaults.md`); `cubic-restart`
restarts slow start after a silence instead of halving; `bbr-bound` is BBR under BBRv3's loss bound, opt-in
(`server/README.md`). *Used by:* the deploy sets none (`deploy/` read), so every reader gets `bbr`; `cubic`,
`cubic-restart` lab scripts; `bbr-bound` none (*measured*: neither variant ran). *Lost without the variants:* the lab's
comparisons; `bbr-bound` is the faster-start patch's partner (TO-DECIDE-12-24 D5). *Native:* the same server, so yes.
*Options:* `bbr` alone; `bbr-bound` as the default; keep `cubic-restart` until T1's phone Wi-Fi rerun. **Sources disagree:**
paths-inventory S2 (12-21) "`bbr-bound` alone has no user", COMPLEXITY-SUMMARY item 6 "Delete the loss-bounded BBR now",
against coordination.md 12-22 "`bbr-bound` or a fixed pacer as default … (the owner leans yes, wants the cause explained
first)". *Right today:* your lean and D5 — the controller is under rework (BBR-START-UNDER-BOUND-FIX), not unused by
intent. **Yours to decide**, as D5 asks; `cubic` and `cubic-restart` wait on T1 (`docs/transport/design.md`).

**10. Two QUIC tuning flags in the default build that no deploy sets: `--initial-window-bytes`,
`--keep-alive-interval-ms`** (`tuning.rs:63–75`). *For:* the first sets how much the server sends before the first
acknowledgement, 38 400 proposed and opt-in (`docs/transport/link-conditions.md` §Re-measured); the second a server
keep-alive, "the only lever" against an idle timeout since a browser has none (`docs/adr/transport-idle-sessions.md`).
*Used by:* lab runs only (`lab/av1/delivery/*`, `lab/devices/arms.json`; `lab/session-survival/cells.sh`,
`first_ask_cells.sh`). *Lost without them:* those arms. *Native:*
the same server. *Options:* (a) removed, (b) behind `lab-levers`, (c) set by the deploy, (d) owned by a live row
(LAB-FLAGS-OWNED's plan; "absent a choice, (b)"). *Recommended:* (c) for the initial window if the proposal is adopted,
else (b); (b) for the keep-alive until an idle-session run says a reader needs it. **Sources disagree:** LAB-FLAGS-OWNED counts
eight default-build flags; at this commit `--initial-rtt-ms`, `--send-window-bytes`, `--segmentation-offload` and
`--send-window-follows-cwnd` are flags of the `lab-levers` build only (`tuning.rs` `#[arg(skip)]`, `lab_levers.rs`,
`server/README.md` §Lab only); only their fields sit in the default types. *Right today:* the code; four of the eight need
nothing but (b), which they have. **Yours to decide.**

**11. Raw QUIC beside WebTransport, `--raw-quic`** (`server.rs:72–74`, `serve_raw`, `common/fod`, `frame-envelope`; about
80 lines, none run). *For:* the paused native client's own protocol (`docs/WIRE.md` §The raw QUIC mapping). *Used by:*
`client/native` only. *Native:* yes — decision.md §7: "at native: on always, the flag gone"; and before it serves a reader
it needs a series address and the system's certificate store (§7, found reading). **Already decided:** "the native
protocol off by default" (you, 2026-12-09); it comes back when native ships.

**12. Two tile readers: io_uring (default) and the blocking pool; `WTPACS_READ_PATH=auto|pool`; `--force-pool-reads`**
(`server/src/media/read_path.rs`, `uring_reader.rs`). *For:* the ring reads a page-cache miss; the pool is the fallback
where io_uring is refused and the build without it; `--force-pool-reads` is the store's lever that makes every read a miss
(paths-inventory S1, "kept by function"). The ring brings a seccomp profile and an SELinux draft (item 31). *Used by:* the
deploy runs the ring; the gate builds the pool; the lab uses both. *Lost without the ring:* nothing measured yet on the
deploy target. *Native:* server side, unchanged. *Options:* "a tie deletes the ring and its deployment surface"
(COMPLEXITY-SUMMARY item 2). **Already decided** to measure first: "more data on the disk readers across machines" (you,
12-22; DISK-READERS-PLAN). Owned by LAB-FLAGS-OWNED in PR 858's owners file, which its brief does not list (item 26).

**13. Four parallel tile reads a session (tile slots,** `TILE_SLOTS`, `read_path.rs`). *For:* reading up to four tiles at
once on a miss. *Options:* "A tie keeps one slot" (COMPLEXITY-SUMMARY item 9, 12-22). **Yours to decide** whether to queue
its one container run (none scheduled; *measured* nothing).

**14. The page's recycle before a stall: `recycleAtBytes`, `--stall-after-bytes`, two contract clauses**
(`downloader.js:280`, `consumer.js`, `server.rs`, `dispatch-rig.ts`). *For:* replace a session before it has carried a byte
budget, against WebKit's stall (bug 319818's shape); the server flag stands in for a server that stops sending. *Used by:*
no page sets the trigger; `lab/session-survival` (retired cells). `recycle()` itself stays for the network change (item 16).
*Lost without it:* nothing measured: the Safari stall is by frames, "whatever their size", which "no `recycleAtBytes`
prevents" (*measured*, macOS runners, `docs/transport/evidence/safari-session.md` §Rerun). *Native:* no. **Sources
disagree:** your keep, "(2) `recycleAtBytes` kept" (2026-12-09), against decision.md §7, "now with the recycle", and
SIMPLIFY-NOW step 1. *Right today:* your keep stands until you change it; the evidence it rested on has moved.
*Recommended:* remove (SIMPLIFY-NOW step 1). **Yours to decide**, the second time: the 12-09 keep was given before the
frames-bound stall was measured.

**15. The opening ask switch, `--opening-ask`** (`server/src/transport/server.rs:60–61`, `main.rs`). *For:* turning off the
ask carried in the session's address, worth −1.13 round trips to a fill's first frame (*measured*, headless Chromium,
`docs/ARCHITECTURE.md` §The opening ask). *Used by:* nothing passes `false`; tests set it off. *Native:* the ask stays, the
switch does not. *Recommended:* remove the switch (SIMPLIFY-NOW step 2). **Yours to decide** (held).

**16. The page's answers to a network change: `networkChange: "redial"|"recycle"`, `transportFileOnFailure`**
(`downloader.js:707–715`, added `9e803b847`, 12-21: "two lab keys, off unless asked"). *For:* dial a new session when the
device's network changes, or read the transport file only after a failed dial. *Used by:* 7 and 1 `lab/` files; no page.
*Lost without them:* the owed runs (`network-change.md` §6 measurement 3, `frames-over-http3.md`'s smallest trial, Android's
Owed item 4). *Native:* no — "in the app the part notices instead" (§7). **Already decided** to wait for those runs (§7:
"after Owed item 4 and those runs"); then remove.

**17. `end_stream` on the wire** (`FodMsg::EndStream`, `endStream()` in both browser clients). *For:* ask the server to stop
a fill. *Used by:* no product client sends it; one lab arm, the wake before *Lossless* (`lab/proposals/r3_arm.sh`). *Native:*
no. *Options:* remove when that wake's phone run is done or dropped. **Yours to decide:** run the wake or drop it
(surface-census holds it "until that wake is run or dropped"; §7 "not now").

**18. The address read twice: `fill:A-B` in the server and in `lab/loopback-relay`, and the relay's `frame:N`**
(`lab/loopback-relay/src/main.rs:162,262`, still asserting `request_frame`). *For:* the opening ask's text; the server
retired `frame:N` on 12-22, the relay did not. *Native:* the one definition is what native's address uses (§7).
*Recommended:* SIMPLIFY-NOW step 3, already built as PR 757 (open, into `claude/release-wire-asks-trim`). **Yours to
decide** (held).

**19. Three server levers in the lab build: `--hold-sessions`, `--fill-resumes-after-asks`, `--advise-tile-names`**
(`lab_levers.rs`). *For:* a dial that never settles; a fill that resumes after asks (`docs/client/evidence/ask-during-a-fill.md`);
tile-name advice, arm T1, not adopted. *Used by:* no runner for the first two; the third by PR 648's owed run (arm A2).
*Native:* `--hold-sessions` yes ("the page dials on every carrier", §7). **Sources disagree:** SIMPLIFY-NOW step 4 removes
`--hold-sessions`; §7 keeps it "and the rig … the page dials on every carrier". *Right today:* §7 is the later word on what
native needs; SIMPLIFY-NOW's step 4 was written from the lab-only census, which did not read §7. *Recommended:* remove
`--fill-resumes-after-asks`; keep `--hold-sessions` while the browser's phone arm is owed; keep `--advise-tile-names` for
PR 648. **Yours to decide.**

**20. The BYOB reader `readMin` and `startOnNeed`** (`client/transport/consumer.js` `LAB_KEYS`, `session.js`,
`ws-session.js`, `downloader.js:205`). *For:* `readMin` reads a stream into the caller's buffer, a second way of reading it;
`startOnNeed` starts one decoder and adds more as frames queue (`docs/ARCHITECTURE.md` §How many). *Used by:* the contract's
rig, the telemetry tests, 2 and 5 `lab/` files (*measured*: `readMin`'s functions never ran). *Native:* no. **Sources
disagree:** "`startOnNeed` and `readMin`: remove" (`claude/delete-lab-hooks`, 12-06; paths-inventory C10, 12-21), against
"keep while those harnesses pass it" / "keep (a contract clause is its user)" (lab-only census §2, 12-25). *Right today:*
the later census, on the fact it states; but a contract clause that tests only a lab key is not a reader's user.
*Recommended:* remove both with their clauses. **Yours to decide.**

## C. The client's code nobody calls

**21. `stats().inFlight` on the TS and WASM sessions** (`frame-session.ts:290`). *For:* a count of frames asked and not yet
come; the downloader keeps its own. *Used by:* contract fakes and rigs. *Options:* drop it ("Drop `inFlight` from the
session's stats", `surface-census/wire.md` C9, 12-22). *Recommended:* drop. **Yours to decide** (no row took it).

**22. Per-frame lab stamps `stamps.mediaReads`, `boot`** (`downloader.js`, `consumer.js`). *For:* the lab's ledger of when
media was read. *Options:* out of the product, built as PR 805 (open). **Yours to decide:** it is in TO-DECIDE-12-24 D1
("two more are ready on 816's tree: PR 805 …").

**23. A start option that the product passes another way: `decodeFirst`; and `decoderWorker`** (`downloader.js:852,907`).
*For:* `decodeFirst` as a start option sets how much of the first want is decoded; the product passes it with each want
instead (`controller.js:293`, `store.want(…, this.decodeFirst)`). `decoderWorker` swaps the decoder's worker for a lab one
(11 lab files, the dispatch contract). *Native:* no. *Recommended:* drop the start option `decodeFirst`; keep
`decoderWorker` as the lab's one decoder seam. **Yours to decide.**

**24. Code with no caller: `valueAt` (`controller.js`, `view.js`, `view-worker.js`), `TransportTuning::default`,
`AdmissionLimits::default`** (tests alone). *Recommended:* UNCALLED-CODE steps 1–2. **Yours to decide** (held).

**25. A second painter, `client/paint/painter.js` and its worker.** *For:* the paint check page and `lab/paint-reuse`; the
viewer paints with `paint-worker.js`. *Native:* no. *Options:* to `lab/` with its users, or kept with its reason in
`client/paint/README.md` (UNCALLED-CODE step 3). *Recommended:* to `lab/`. **Yours to decide** (held).

**26. The owners of the guard's settings do not match their rows' briefs** (PR 858, `scripts/settings-owners.txt`). Not a
second way but a gap that would turn the gate red: the owners file gives UNCALLED-CODE eight client options (`decodeFirst`,
`decoderWorker`, `networkChange`, `readMin`, `recycleAtBytes`, `refuseWebCodecs`, `startOnNeed`, `transportFileOnFailure`)
that its brief does not mention, and LAB-FLAGS-OWNED `--force-pool-reads` and `WTPACS_READ_PATH`, which its brief does not
list; the gate fails when those rows end with any still in the code. Items 12, 14, 16, 20, 23 and 27 here are where each
is decided. *Recommended:* when you answer those items, the rows' briefs take the answers. **Yours to decide** only as those
items are.

**27. `refuseWebCodecs`** (`client/decode/av1.js`). *For:* forcing dav1d where WebCodecs would decode, so the gate checks
dav1d in a browser (`demo-check.mjs --refuse-webcodecs`; "the gate's only browser check of dav1d", lab-only census §2).
Not a second way: dav1d is the only route above 10 bits and where WebCodecs is absent (paths-inventory C3). **Already
decided** by function (C3, "kept by function"); listed because the owners file asks a row to decide it.

**28. The client's telemetry recorder, `client/telemetry/`** (1 342 lines; *measured*: loaded only by `lab/harness/shell.js`).
*For:* recording a visit's transport for the team. **Already decided,** and the code is behind the decision: "the server's
telemetry is product code" (you, 2026-12-22, TELEMETRY-INTO-PRODUCT, moved by PR 604), and "a user's yes is the only switch
the client's telemetry has, and a deployment that wants none shows no option" (you, 12-18). No product page loads the
recorder yet, so there is nothing for the reader's yes to switch on. Not a choice to make again: the work to wire it is
TELEMETRY-INTO-PRODUCT's line, and UNCALLED-CODE leaves it out ("TELEMETRY-INTO-PRODUCT decides it").

## D. The operator's deploy

**29. Two image builds: `deploy/Containerfile` and `Containerfile.prebuilt`.** *For:* `.prebuilt` wraps a binary built
outside the daemon, "so the compile cannot be pinned to chosen cores there" (`deploy/README.md`). *Used by:* nothing in CI
or the deploy builds it; `server_start_test.sh` and `check_lab_absent.sh` check it. *Options:* remove; keep for a pinned-core
build. *Recommended:* remove, unless you build images by hand that way. **Yours to decide**, the question paths-inventory
§Groups named and nobody asked: does any workstation or host still use it?

**30. `deploy/build-arm64.sh`** (a cross-build under emulation, 41 lines). *Used by:* nothing; CI builds arm64 on native
runners ("one runner per platform, not emulation", `image.yml`). *Recommended:* remove. **Yours to decide** (D2, "Nothing
runs it").

**31. The SELinux module `deploy/wtpacs_io_uring.te` against `label=disable`.** *For:* letting the ring (item 12) run
under SELinux; "untried", not shipped. *Used by:* `lab/scripts/workstation_run.sh`. **Yours to decide**, as
`deploy/README.md` already puts it: "the owner's call: `label=disable` or a policy module granting `io_uring { allowed }`;
neither ships." It goes if item 12 removes the ring.

**32. The `<commit>-stats` image tag** (`.github/workflows/image.yml:86`, `deploy/name-main-images.sh:8`). *For:* a second
name for `-dev`, "for a host whose deploy.sh predates `-dev`" (its comment). *Used by:* `lab/host/deploy.sh` pulls `-dev`.
*Recommended:* remove both names of it. **Yours to decide** (D12; you would know whether such a host remains).

**33. `VIEWS`, a setting with one value** (`deploy/web-files.sh:8`, `Containerfile`, `compose.yml`). *For:* choosing the
view candidates the image carries; the other candidate was removed 12-15. *Recommended:* remove the variable. **Yours to
decide** (D6).

**34. Two defaults for `WS_URL`**: `wss://127.0.0.1/` in `deploy/compose.yml:20`, empty in `deploy/server-start.sh:6`.
*For:* the WebSocket fallback's address in the transport file; the empty one means no fallback when the script runs
outside compose. *Recommended:* one default, in compose; the script's empty value documented as "no fallback". **Yours to
decide** (D13).

**35. `deploy/check_equivalence.sh --cert [PEM]`**, the certificate chain check alone. *Used by:* no caller (the check
itself runs in the image and `--local` modes). *Recommended:* remove the mode. **Yours to decide** (D11).

**36. The `cert-compression` feature** (`server/Cargo.toml:34`, the gate builds it). *For:* compressing the certificate
chain in the handshake (`ARCHITECTURE.md` §What production adds). *Used by:* the gate, `lab/scripts/cert_chain_cells.sh`;
no deploy turns it on. *Options:* the deploy turns it on; remove it. *Recommended:* turn it on only with a measured gain on
a real chain, else remove. **Yours to decide** (S9).

## E. The build and the lab's place in it

**37. The lab's controller compiled into the server's workspace: feature `lab-classify`, `Congestion::CubicClassify`,
`lab/cc-classify`** (`server/Cargo.toml`, `main.rs`, `tuning.rs`, root `Cargo.toml:18`, `Containerfile:27–28`). *For:* a
Cubic that classifies losses, a lab study. *Lost without the link:* a server build with that controller; the crate stays in
`lab/`. *Recommended:* "cut the link: drop the feature, the dependency and `Congestion::CubicClassify`" (paths-inventory
B2). **Yours to decide** (no row).

**38. Lab crates in the product's workspace and image build stage** (`Cargo.toml:18–21`: `lab/cc-classify`,
`lab/noise-ingest`, `lab/http3-get`; `Containerfile:27–32`). *For:* one `cargo` workspace for everything. *Lost without:*
the lab builds its crates on its own. *Recommended:* the workspace split CLEAN-PRODUCT asked (item 16, "yes/no", 11-11).
**Yours to decide**, waiting 44 days, the oldest here.

**39. The gate checks that the lab's patches still apply** (`scripts/gate.sh:367`, `lab/disk-access-bench/arms/*.patch`).
*For:* keeping the disk bench's arms current. *Lost without it:* a stale patch found when the bench runs, not at the gate.
*Recommended:* "cut the gate step" (paths-inventory B7). **Yours to decide.**

**40. Two dav1d exports nothing calls, `av1_next` and `av1_layer`** (`client/decode/wasm/dav1d/dav1d_wrap.c`, the built
`dav1d.js`). *For:* the scalable AV1 walk, removed 12-22 (`8860d980f`). *Recommended:* "They go with the next decoder
rebuild" (AV1-UNUSED-OUT); no rebuild is queued. **Yours to decide** whether to queue one.

## F. Second ways you chose to keep (listed so they are not asked again)

**41. Three transport clients: `ts` (WebTransport, the default), `wasm` (Rust WebTransport), `ws` (TS over a WebSocket).**
*For:* the WASM client is a second product client of one wire; the WebSocket is the fallback where UDP is blocked.
**Already decided:** "We want two product clients" (you, 2026-10-16, confirmed 2026-12-11; `docs/CLIENTS.md`,
paths-inventory C1); "the WebSocket fallback replaces the race" (you, 12-22). decision.md §7 calls the WASM client "a
candidate on its own, the owner's": your 12-11 word is the later answer, so it is not asked again. *Native:* `ws` stays in
the page inside the app; `wasm` "no: one browser client is enough" (§7's theory, not your word).

**42. dav1d's build variants and tooling** (`client/decode/wasm/dav1d/build.sh`: `plain`, `simd`, `simd-mt`, `simd-prof`).
**Already decided:** "the wasm client along with everything it needs, including decoders and build tools, is considered
another product path. We keep them" (you, 2026-10-16).

**43. The paused native client, `client/native`.** **Already decided:** "we are pausing the native path. we will merge it,
and in the future keep experimenting with it" (you, 11-15). The new native part (the app's network) is its own line.

**44. Two ingests: the Python one and the Rust one** (`ingest/`). **Already decided** for now: "the **Rust** ingest is to be
the product's one, later (item 1: nothing removed now, ingest is not a priority)" (you, 12-22).

## G. Failures no test reaches and no lever can (CODE-NOT-RUN-IS-TESTED, 2026-12-25)

Each a block a reader can meet that neither a visit nor a test runs, and that the store's or the transport's test levers
cannot reach (`docs/what-the-tests-reach.md`, PR 876). Nothing here is a second way: the choice is between a new test
lever in the product, a lab run on a real disk, or leaving it proved by reading.

**45. A slow disk's real miss** (`frame_store.rs:108`, `:196`: RWF_NOWAIT answering EAGAIN part-way and at the probe).
Only a real page-cache miss makes it; eviction is not a lever (CLAUDE.md); `force_short_reads` stands in and is tested.
*Recommended:* leave it so, covered by the stand-in. **Yours to decide.**

**46. A failing device's own error** (`frame_store.rs:149`, a real read error's message; `uring_reader.rs:74`, an io_uring
completion carrying an errno; `read_path.rs:384`, a failed read still owned by the slot it must reuse, *not settled*).
*Options:* a fault lever on the ring (a new lever in the product), or a lab run on a failing block device (dm-error).
*Recommended:* the lab run, once, for `read_path.rs:384` alone. **Yours to decide.**

**47. A WebSocket Close read while a socket write fails** (`websocket.rs:293–294`, a lost link). Nothing orders the two in
a test. *Recommended:* leave it proved by reading; the close-mid-fill test takes the other branch. **Yours to decide.**

**48. A dead check in the bundle reader** (`format.rs:104`: `prefix_len` is handed a whole header always, so "bundle too
small" never fires; a short file fails at its read, now tested). *Recommended:* remove the check. **Yours to decide.**

## Not listed, and why

Removed already (21 of the census's 54, each with its commit there); the census's *keep by function* rows that are one path
with values (C5, C11, C13, C14, S10–S13, D3–D5, D7–D9); features off in the product build whose flags and modules are out of it
(`lab-levers`, `lab-frame-cache`; the server's `telemetry`, product code by your 12-22 word, off unless built in); and the 834 server lines
no visit ran that `docs/what-the-product-runs.md` classes as the cold read, the proxy's path or error handling (the
product's one way, not a second one; CODE-NOT-RUN-IS-TESTED tests them).
