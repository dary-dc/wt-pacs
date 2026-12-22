# What the complexity earns: the short list for the owner

Row COMPLEXITY-SUMMARY of `docs/queue-measure-2026-12-22.md`, 2026-12-22. Written from the five skeptic pages
(`docs/queue/COMPLEXITY-{SERVER,CLIENT,DECODE,INGEST,BUILD}/page.md`) and the defence that answered them
(`docs/queue/COMPLEXITY-DEFENCE/page.md` and its five area pages), all read at `claude/release-v0` `aa8e4958e`. Nothing was
run, built or edited for this page; every number is quoted from those pages with the label they give it: *measured*,
*derived* (worked out from measured numbers or the code), *theory*, *source* (a document or a vendor says so).

**Fixtures and limits of every number here.** 19 tomosynthesis volumes of one dataset, three of them timed; the ultrasound
cines are lossy-sourced, a function check only; 4-core cloud containers without a GPU, software video decode, headless
Chromium; the userspace relay or netem standing in for a radio; one phone on one home Wi-Fi evening (2026-11-11). **Nothing
here was measured on a phone over cellular.** Defect counts come from commit messages, so each is a floor.

## The bar this page uses (a draft: you set it)

A mechanism **stays** when it does one of these:

* **(G) it guards**: it prevents a wrong picture, lost data, a security hole or a dead session;
* **(S) it saves a reader time**: at least 100 ms, or 10 % of a wait, *measured* on the target links (a phone on Wi-Fi or
  cellular);
* **(E) it saves more elsewhere** than it costs (server CPU at real load, bytes on the hospital's link, a reviewer's time).

Under each candidate, *Bar* says where it falls today and *Moves if* names the number that would change that.

## The twelve candidates

Ordered by cost over benefit, highest first. Eight are "the skeptic holds" (it costs more than it gives on today's
evidence); four are "only an experiment tells", and the experiment is named.

### 1. The second ingest and the harness that keeps the two equal

* **What it is.** A Rust copy of the Python ingest (the step that turns DICOM into what the server serves), written for the
  day the hospital-side parser hands over its output, plus a Python stand-in for that parser and a harness that checks both
  ingests write the same bytes.
* **Cost.** About 676 lines of Rust and 142 of its tests, 341 lines of stand-in and harness; second copies of the group
  reader, the HTJ2K encoder and the lossy-quality code; two defects, both in the harness.
* **What a reader would lose.** Nothing: the product runs the Python ingest. Lost is a ready path for a parser output that
  no one produces yet.
* **Proposal.** You choose which ingest is the product; the other leaves the product tree (to `lab/` or a branch).
* **Bar.** Fails G, S and E. **Moves if** the parser's output gets a producer: then the question flips to which copy to drop.

### 2. The io_uring disk reader and what it makes the deployment carry

* **What it is.** On a cold read the server asks the kernel for the rest of a frame in one round trip instead of handing it
  to a pool of blocking threads. To run in a container it needs its own 883-line security profile (seccomp), raised memory
  and file limits, a draft SELinux module, and it forces podman-compose.
* **Cost.** About 280 lines with `unsafe` code and a safety contract, about 12 tests, four defects of its own (freed memory
  under a live read, a lost completion that hung a wait, a panic, the kernel writing into a handed-off buffer); a wider
  kernel surface "which seccomp cannot judge".
* **Benefit on file.** *Measured*, CPU and threads only, on three hosts with three answers: −45.4 % CPU per read in one
  sandbox, a tie on the workstation, 5 threads against 125–135 at 64 readers. For a reader: microseconds against 13–200 ms
  per frame on the wire. The latency claim was already retracted. The defence's case is *theory*: at 256 sessions with four
  reads each, 1 024 reads could queue behind the pool's 512 threads on cloud storage.
* **What a reader would lose.** Nothing measured; possibly a tail at full load (theory).
* **Proposal.** Run the test that was always owed ("P0"), no rebuild needed: on the deploy target, the ring against the
  thread pool, interleaved, 64 and 256 cold sessions. Its pre-set rule stands: a tie deletes the ring and its deployment
  surface.
* **Bar.** Not G; not S; E unmeasured on the target. **Moves if** P0 shows the pool saturating (CPU or reader p99) where the
  ring does not.

### 3. Lab code compiled or shipped inside the product

* **What it is.** Switches and helpers that only the lab uses, living in product modules: the server's planner `served`
  set (about 15 lines), four lab arms in the server's send and read types (about 70 lines, 6 tests), three of the four
  frame-clock sources in the viewer (about 35 lines, flaky tests), the paint "settle" timer (14 lines loaded on every visit,
  plus about 230 lines of check pages in the product folder; it once *caused* a wrong lab verdict), `painter.js` (62 lines,
  used by one check page), the JS range pass (21 lines, runs only with a stand-in decoder), a deferred GPU start that buys
  nothing (a few lines), and the 100 ms progress throttle (whose only measured effect is a check flake).
* **What a reader would lose.** Nothing: every one is off or unreached in the product. The lab keeps each behind its lab
  build flag or in `lab/`.
* **Proposal.** Move them behind `lab-levers` or into `lab/`, one change per area; keep the server's stall arm in the lab
  build (it is the only server-side stand-in for two WebKit bugs).
* **Bar.** Fails G, S, E. Nothing would move it short of the product adopting one of the arms.

### 4. The lossless AV1 route

* **What it is.** The Python ingest can write lossless AV1 (about 150 lines, five options, two defects), and the decoder
  carries paths for it: a split high/low payload, colour transforms, 4:2:0 grey, a spatial-layer walk (together about 135
  lines and about 300 test lines, two more defects).
* **Benefit on file.** *Measured*: the per-series codec rule adopted AV1 for **no** series; every product series is HTJ2K.
  *Measured* in a container: AV1 fills first where the wire is slower than its decoder.
* **What a reader would lose.** Today, nothing. If AV1 won on a phone, a faster fill on slow links.
* **Proposal.** The 4:2:0 grey and the spatial-layer walk go now (no ingest writes them). The rest waits on one run: a phone
  on Wi-Fi, a tomosynthesis volume, lossless HTJ2K against lossless AV1, interleaved (the ultrasound as a function check).
  If HTJ2K wins or ties, the route moves to `lab/` with its decoder paths.
* **Bar.** Not G (the formats it guards are not served); S unmeasured on a phone. **Moves if** AV1 fills ≥ 10 % sooner on
  the phone.

### 5. The lab and native-client steps in the product's gate, and the nightly timing job

* **What it is.** Of the gate's 934 s on the CI runner, about 108 s (12 %, *measured*) builds and checks lab tools, and 68 s
  checks a native client that ships to no one. A nightly job times a branch frozen since 2026-11-04: every run since prints
  "nothing landed".
* **Cost.** About 3 minutes on every push; of 27 red gates (12-16 to 12-22) none stopped on a lab step (*measured*). The
  nightly job: 100 lines of workflow, 200 of scripts, and nothing timed in seven weeks.
* **What a reader would lose.** Nothing. A reviewer would see a broken lab tool on a side job instead of a red gate.
* **Proposal.** Lab steps to their own non-blocking job **except** four deploy tests and the host-name leak guards that sit
  inside `lab:` steps (those must stay blocking); native steps only when `client/native/` or its dependencies change;
  the nightly job's schedule removed (the script and its manual trigger stay).
* **Bar.** Fails S; E favours the move (minutes per push against no catch on record). **Moves if** a longer window shows lab
  steps catching product breakage.

### 6. The extra congestion controllers

* **What it is.** Beside the default (`bbr`), two home-made controllers: a loss-bounded BBR (about 165 lines) and a Cubic
  that restarts slow start after a silence (148 lines, 13 tests, three defects, one a +491.5 ms misfire).
* **Benefit on file.** Loss-bounded BBR: a 206 → 50 ms standing queue on the relay, but every one of those runs was voided,
  and it failed its own pre-registered rule. Cubic-restart: *measured* on the relay, 4.6–6.6 s off every fill where the
  radio drops a blink; it won the one real Wi-Fi evening, before frames were ranked; whether a real radio drops or holds a
  blink is unverified.
* **Proposal.** Delete the loss-bounded BBR now. Keep Cubic-restart until one Wi-Fi rerun, `bbr` against `cubic-restart`
  with ranked streams, interleaved; the loser goes (this also tests the default).
* **Bar.** Loss-bounded BBR fails all three. Cubic-restart: S would pass by a wide margin **if** radios drop blinks.
  **Moves if** the rerun shows it ≥ 100 ms ahead of `bbr` (keep, maybe as default) or tied (delete).

### 7. The carried QUIC patch for a repeated first packet

* **What it is.** A 117-line patch to the QUIC library, applied to every build, plus about 20 lines of plumbing, that
  answers a phone's repeated first packet sooner. It is switched off in every deployment.
* **Benefit on file.** *Measured* on the relay at 1 % loss: on the 0.8 % of Chromium opens that lose part of their first
  flight, ready at 248–252 ms instead of 467–471 ms with the setting you chose on 2026-10-14 (about 220 ms better, about one
  open in 125).
* **What a reader would lose.** Nothing today (it is off).
* **Proposal.** Drop the patch; its evidence stays in `docs/`.
* **Bar.** As shipped (off), fails all three. Switched on it would pass S's 100 ms on those rare opens, on the relay only.
  **Moves if** you would rather ship it on: then it needs a phone measurement, not deletion.

### 8. The QUIC-or-WebSocket race in the client

* **What it is.** Dials QUIC and a WebSocket at once and keeps the first ready, for networks that swallow UDP (a QUIC dial
  then waits out Chrome's 4-second timeout: *measured* 4 004 ms of blank viewer).
* **Cost.** 40 product lines, 136 lines of contract checks, a bundle entry and two absence-check scans.
* **What a reader would lose.** Nothing: no page can select it; the shipped fallback is `?client=ws`. On loopback the race
  picked the WebSocket 57–58 times in 60, which would cost the reader QUIC's independent streams.
* **Proposal.** Your call between two: remove it, or wire an automatic fallback into the product as a transport decision.
* **Bar.** Unreached, so fails all three. Wired in, it would be a G (dead-session) guard on UDP-blocking networks
  (*source*: Chrome's field data puts such networks near 5 %). **Moves if** you decide the product needs an automatic
  fallback.

### 9. Four parallel disk reads per session (tile slots)

* **What it is.** The server reads the current frame and up to three named upcoming ones at once.
* **Cost.** About 225 lines and about 10 tests; one defect of its own (a jump that waited on an abandoned read-ahead).
* **Benefit on file.** *Measured*, server-side: +73.8 % reads a second on loopback, −42.1 % p50 on a cold workstation read
  (816.6 → 470.6 µs). For a reader: about 0.5 ms per 16 cold tiles against tens of milliseconds a frame on the wire; a tie
  is predicted, not measured.
* **Proposal.** One run in a container (a one-line build arm): 1 slot against 4 through the relay at 20 Mbit/s, 50 ms, 1 %
  loss, the miss forced through the store's test lever. A tie keeps one slot.
* **Bar.** Not G; S unlikely by theory; E (sessions per core) is the defence's case. **Moves if** tile p99 or CPU per
  session differs beyond the A/A spread.

### 10. The resumable upload from the hospital, and its supersede logic

* **What it is.** The carrier that brings studies from the hospital resumes a dropped upload from where it stopped (built
  to an IETF draft), with a script that retries for up to a day; a newer request ends an older stuck one at once.
* **Cost.** About 300 protocol lines, 115 lines of script, about 1 000 test lines with a fault proxy; supersede about 60
  lines and an async state machine.
* **Benefit on file.** *Derived* only: a whole-package retry costs ≤ 5 % while a drop is rarer than ten upload times, and up
  to 5.72× (a 500-image CT over 1 Mbit/s, a drop every 5 minutes). How often a site's link drops has **never been measured**.
  No data is lost either way: a whole retry also arrives intact.
* **Proposal.** Ask one site to log its upload drops for two weeks; meanwhile run the pre-registered netem test.
* **Bar.** Not G; not a reader's wait; E unmeasured. **Moves if** drops are frequent enough that a whole retry costs > 10 %
  of the upload time.

### 11. How the AV1 decoder is loaded in the browser

* **What it is.** The decoder's glue code is evaluated with `new Function`, and dav1d (the software AV1 decoder) is fetched
  on every visit while the session dials, whichever decoder will run.
* **Cost.** The deployed page must allow `'unsafe-eval'` for every script (a **security** cost); the glue misses the
  browser's code cache; about 244 KB gzipped fetched where hardware decode serves every frame.
* **Benefit on file.** *Measured* (one 4-core host, headless Chromium, 20 Mbit/s): the unbuilt alternative, probing
  hardware decode first and fetching dav1d only on a refusal, gave the first picture **128 ms sooner** on both routes.
* **What a reader would lose.** Nothing measured; the glue's pre-run hash would be replaced by hashing the WASM only.
* **Proposal.** An ES-module glue (allows the narrower `'wasm-unsafe-eval'`) and dav1d fetched on refusal; then one phone run
  to confirm the 128 ms.
* **Bar.** The change, not the mechanism, passes: G (a narrower script policy) and S (128 ms, measured on a desktop host,
  not yet a phone). **Moves if** the phone run shows no first-picture gain: the security half still stands.

### 12. Code with no producer or no caller (ingest, carrier, server)

* **What it is.** The receiver's `update` package kind and whole-series revisions (about 60 lines; no sender writes them),
  an empty `Downstream` hook (about 30 lines), a carrier DELETE, one-shot POST and a dead `transport` key (about 30 lines,
  the POST opening an unbounded-length case up to 8 GiB), the study database's WAL mode with no reader (and it may break a
  read-only mount), `check-fastpath` (118 lines, no tests; the server already warns at start), the plain-metadata branch
  (zstd never lost in 56 pairs), the server's digest pairing (about 12 lines; every digest is refused after a wasted
  reopen), and one store per series (about 110 lines saving 64 B–5.4 KB a session).
* **What a reader would lose.** Nothing. Kept by the defence nearby, and **not** in this list: the receiver's refusal to
  place an older revision over a newer one (it stops lost data, and revisions ≥ 2 are produced today).
* **Proposal.** Refuse by name what has no producer; drop the rest. `pacs-verify` (292 lines, 446 of tests, a rot-at-rest
  scrub) waits until a study database is deployed, then it becomes a G guard and stays.
* **Bar.** Fails all three. **Moves if** a producer appears (the hospital sends metadata updates, a reader of the study
  database is built).

## Smaller open questions, one line each (an experiment decides; none needs you now)

* **`startOnNeed`** (one decoder first, more on demand; off): decoder CPU ×0.86–0.95, fill within 1 % in 11 of 15; a phone
  fill decides whether the energy saving is real.
* **Level delivery** (a reduced picture first): first picture ×0.59 on the relay, the full fill ×1.58–5.18 slower; a phone
  on Wi-Fi decides; it is already your switch.
* **`readMin`** (read a frame whole; off): −38 MB renderer peak a fill against re-dials below 44 kbit/s; a phone fill.
* **`recycleAtBytes`** (replace a session before a byte budget; kept by decision): one iPhone 61 MB fill on and off.
* **Two dispatch queues**: no number; a decode-bound fill, one queue against two.
* **Duplicate dispatch-rig clauses**: four of seven pairs not yet mutation-tested.
* **The wire buffer ring**: −19.2 MB desktop peak, measured before the frame cache, which now copies every frame; ring 8
  against 0 with the cache on.
* **The two-pass paint**: measured on a software GPU only; one phone or GPU bench, one pass against two.
* **256 MiB of decoded frames**: the bound stays (unbounded is 5–9.7 GB); the figure is assumed: a timed scroll, 256 against
  64 MiB, on a phone.
* **The frame buffer pool**: +7.4 % reads a second; the no-pool arm never ran.
* **The 2 s finish grace**: a data-loss guard by theory; grace 0 against 2 s with a client that closes after its last ask.
* **The profile-guided build**: −13 % server CPU per MB measured, unused; matters only if a core saturates at release load.
* **The level-decode test** is not in the gate; whether level decode stays is your switch.
* **Lossy AV1 at optimal quality** (off): the view is 0.10–0.28 of HTJ2K's bytes on tomosynthesis (*derived*), the
  product's target case; it waits on the visually-lossless quality measurement, and its two copies on item 1.

## Worth keeping, once doubted (the defence held), one line each

* **The 15 s per-ask waiter**: the 3 s stall watch doubles and never resets (24 s after three firings), so this is the
  first detector of an owed frame (G, dead session; *derived* from code).
* **The three-decoder overlap**: fill −12 to −19 % at 1× with three decoders (*measured*; the doubt quoted a one-decoder
  run) (S, container).
* **WebCodecs first, the depth cut, our own OpenJPH build**: measured faster on every stream; cold ask ×0.715 (S, desktop).
* **The pool of three decoders**: the only parallel decode on every iPhone.
* **The per-layout WebCodecs probes and the decoder-build pin**: wrong pixels on record in two engines; a phone ran a stale
  build (G, wrong picture).
* **The WebSocket carrier**: the only session on a UDP-blocking network (G, dead session).
* **The GSO patch**: −9 to −21 % CPU per read at the shipped cap, adopted (E).
* **Health probe, admission bound, connection migration, 8 asks ahead**: each guards a hang, an overload or a network change (G).
* **The coded-frame cache, the memory bound, keep-ahead presets, `askDepth` 4, telemetry, touch and full screen**: your
  decisions, each with a reason on file.
* **The receiver's older-revision refusal, the read-back verify, the audit text, addition merge**: lost-data guards (G).
* **The dev image on both platforms**: its red runs were a registry flake that also hit the product push.
* **The browser-compatibility check**: the only early warning of a browser changing its WebTransport draft (G), once
  scheduled (~3 min).
* **Two servers for the page's files** (the equivalence check caught real serving differences twice) **and the request-count
  gate** (a mutation-tested guard on the asks, reads and bytes a phone pays, 40 s): G, wrong picture.

## The runs that would settle most

1. **P0 on the deploy target** (item 2, and the deployment surface): no rebuild, a flag.
2. **One phone on Wi-Fi**: `bbr` against `cubic-restart`, view against level delivery, HTJ2K against lossless AV1, the
   dav1d-on-refusal first picture (items 4, 6, 11, and two one-liners).
   *Corrected 2026-12-22 (the owner):* HTJ2K against lossless AV1 is dropped from this run, no phone run for lossless AV1:
   item 4's route moves to `lab/` without it (AV1-LOSSLESS-TO-LAB).
3. **One container session**, interleaved: 1 against 4 tile slots, pool on and off, grace 0 and 2 s, ring 8 and 0 (item 9
   and three one-liners); times compared between arms only.
4. **One site's drop log for two weeks** (item 10).

## For the owner, in plain words

Of the 88 places the skeptics doubted, twelve are worth your decision. Six can go with nothing lost to a reader: the second
ingest (once you say which ingest is the product), the lab code inside the product, the lab steps slowing every push, the
loss-bounded controller, the QUIC patch that is never switched on, and the code no sender or page reaches. Two you have to
choose a direction on: the client's QUIC-or-WebSocket race (remove it, or make an automatic fallback part of the product),
and the lossless AV1 route (it serves no series today). One is a change that looks better on both counts: loading the AV1
decoder differently closes a hole in the page's script policy and showed the first picture 128 ms sooner on a desktop host.
The rest wait on one run each, and the biggest is the disk reader: one test on the server that will serve readers, already
designed, decides whether a large, security-sensitive piece of the server and its deployment stays. Everything that guards a
correct picture, an upload or a live session stays, whatever it costs. Nothing has been changed; the bar above is a draft for
you to set, and each item says which number would move it.
