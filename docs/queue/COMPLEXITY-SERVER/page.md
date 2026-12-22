# What the server's mechanisms earn: the skeptic's page

Row COMPLEXITY-SERVER of `docs/queue-measure-2026-12-22.md`, by §The skeptic's brief. Read, not run: `server/`, `common/`,
`patched/`, `patches/` at `claude/release-v0` `aa8e4958e` (2026-12-21). No code edited, nothing decided, no run. 2026-12-22.

**What this page does not repeat.** The option paths are listed as S1–S13 and M1 in `docs/paths-inventory.md` (PR 595, branch
`claude/paths-inventory`); the merge audit is `docs/queue/COMPLEXITY-AUDIT-report.md`. Where a mechanism here is one of those paths, the
ID is given, and this page asks only what it **earns**.

**Fixtures and limits of every number below.** Every number is quoted from a file in the tree at `aa8e4958e`, with its label and
the condition it was taken on. Nothing in this area has been measured on a phone over cellular. The one real wireless reading is one
home Wi-Fi evening (2026-11-11, server wired, `dbts_b1-q8-g8`, 11–12 fills an arm; `docs/transport/transport-conclusions.md:358–404`).
Everything else is loopback, the userspace delay/loss relay with picked profiles, a 4-core cloud container, or the cloud rig.
Defect counts come from `git log --no-merges` after unshallowing the clone. DA = `docs/adr/disk-access.md`;
TC = `docs/transport/transport-conclusions.md`.

**The scale that judges speed claims** (*derived*): one frame takes 13–66 ms on the wire at 20 Mbit/s for 32–164 kB, and 200 ms
for a 503 kB tomosynthesis frame (20 ms at 200 Mbit/s). The largest read-path saving per frame on file is about 0.1 ms (DA:94,
DA:199). So a read-path mechanism's claim is server CPU, threads and memory per session, not what the reader waits for.

## Ordered by cost over benefit (15 in full)

Cost counts product lines without tests, the tests that name the mechanism, its states and options, and the fixes it needed.
Benefit is the best number on file, with its label and condition.

### 1. The repeated-Initial reply: a carried quinn-proto patch behind a lab flag
* **What it does.** When a client repeats its first packet, the server resends its lost handshake flight straight away instead of
  waiting for its own timer.
* **Cost.**
  * `patches/quinn-proto-0.11.19-reply-repeated-initial.patch`, 117 lines, applied to every build.
  * About 20 lines of plumbing in `tuning.rs`, `lab_levers.rs` and `main.rs`.
  * Two tests (`server.rs:2294`, `:2306`), and one more thing to rebase at each quinn-proto bump (`scripts/patch_crate.sh`'s
    `WHAT`).
* **Benefit.**
  * In the default build, none: the flag is off, and the server takes it only with `lab-levers` (S6).
  * *Measured* on the relay, 2026-10-14 (TC:1866–1941). +699.5 to +701.0 ms on Chromium when the first flight is lost, which is 0.8 %
    of its opens at 1 % loss. The rule failed on Firefox at +639 ms.
  * One spurious flight on every Chromium open over a slow link (TC:1919–1926).
  * *The owner's reading* (TC:1936): "H over R — the same browser gain from a setting, not a carried quinn-proto patch". Draft #41,
    which made that change, is closed. Neither is adopted.
* **Simplest replacement.** Remove the patch, the flag and the two tests, or adopt `--initial-rtt-ms 100` as the owner read it. Lost:
  nothing in the default build.
* **Experiment.** None needed. This is the owner's open decision from 2026-10-14.

### 2. The loss-bounded BBR (`--congestion bbr-bound`, S2)
* **What it does.** It caps BBR's window after a round that loses more than 2 % of its packets.
* **Cost.** `loss_bound.rs`, about 165 lines, 4 unit tests and one controller choice. TC:3031 counts "261 lines fewer" with its
  wiring.
* **Benefit.** It failed its own pre-registered rule: 2.82 % of its packets met CoDel against the 2 % bar, and it was "+375 ms over
  `bbr` paired, lower in 0 of 5 rounds" at 4 % loss (TC:562–602). Measured on the relay, 4-core host. TC calls it "an opt-in nobody
  should pick" (TC:637).
* **Simplest replacement.** Retire it, as the bounded BBR was. Lost: nothing measured.
* **Experiment.** None needed.

### 3. The planner's `served` set and `fill_resumes`
* **What it does.** It remembers which fill frames an ask has already served, so that the fill skips them.
* **Cost.** A `BTreeSet` a fill, about 15 lines in `planner.rs:43–113`, and 5 of the planner's tests (`with_fill_resumes_*`).
* **Benefit.** None in the product. Read from `planner.rs:97–114`: unless `fill_resumes` is set, the fill is cleared before an ask's
  branch runs. So `served.insert` never runs, and `unserved_from(from)` is `Some(from)`. `fill_resumes` is set only by
  `--fill-resumes-after-asks` (S6). Its proposed comparison is not run (`docs/WIRE.md` §175).
* **Simplest replacement.** Put it behind `lab-levers`, or delete it. Lost: nothing in a deployment.
* **Experiment.** The lever against the product, interleaved, would decide whether to adopt it. That decision is a different
  question from this one.

### 4. Lab arms compiled into the product's send and read path (beyond S6's flags)
* **What they are.**
  * In `link.rs` (`:23–26`, `:76–96`, `:194–199`): the byte stall `stall_left`, `cwnd_ahead` and `within`.
  * `advise_tile_names` / `advising_past_slots`: `pipeline.rs:48–96`, `read_path.rs:331–396`, `server.rs:175–214`.
  * The two-frame window `windowing_two_frames`: `read_path.rs:140–217`.
  * Only the flags are gated. The fields and branches compile into every build, always `false`/`None`.
* **Cost.** About 70 lines and about 6 tests. The audit found "the arm is in product modules: `TileReader` carries its field"
  (`docs/merge-readiness.md:103`).
* **Benefit.** None, by their own verdicts:
  * `--advise-tile-names`: "not adopted — misses fall, the wall ties" (DA:902).
  * The two-frame window: "not adopted — a tie" (DA:903).
  * `--send-window-follows-cwnd`: "stays a lab lever: its rows do not favour it" (`docs/adr/stream-shape.md:451`).
  * The stall emulates WebKit bugs for the client's deadlines (`docs/ARCHITECTURE.md:1727–1812`). That is worth keeping in the lab,
    but not in the product's types.
* **Simplest replacement.** `cfg(feature = "lab-levers")` on the fields, as `lab_frame_cache` already is. Lost: nothing in a
  deployment.
* **Experiment.** None needed.

### 5. Raw QUIC, the second protocol on the endpoint (`--raw-quic`, S4)
* **What it does.** It serves the same envelopes on ALPN `wt-pacs/1` without HTTP/3, for the native client.
* **Cost.**
  * About 35 lines in `server.rs` (`:63–65`, `:288–290`, `:332–338`, `:391–409`).
  * About 30 lines of `QuicSession::Raw` / `QuicSend` arms in `link.rs` and `wire.rs`.
  * 3 tests (`server.rs:964`, `:979`, `:998`).
  * A review finding: "code reachable from the internet that no reader uses" (`docs/reviews/pr-450.md:65`), closed by turning it
    off by default.
* **Benefit.** None for any reader. The client it serves was "Paused 2026-11-15, the owner's" (`docs/native/README.md:3`).
* **Simplest replacement.** Delete it. Lost: the paused native client's dial. `git` keeps it for a restart.
* **Experiment.** None needed. Whether the paused line is coming back is the owner's call.

### 6. The io_uring ring for tile misses (feature `uring`, default on; S1)
* **What it does.** On a session's first miss it builds a ring and reads the rest of a frame with one kernel round trip, instead of
  a blocking-pool thread.
* **Cost.**
  * About 280 lines: `uring_reader.rs:1–129`, plus `Ring`, `submit_tail` and the ring arms of `escalate`, `wait` and `Drop` in
    `read_path.rs`.
  * One `unsafe` block, one `unsafe fn`, and a drain-before-free SAFETY contract (`uring_reader.rs:93–117`, `read_path.rs:529–545`).
  * Operator state: a memlock and nofile sizing, and `deploy/seccomp-uring.json`, which reopens io_uring's surface "which seccomp
    cannot judge" (DA:708).
  * About 12 tests.
  * Six fixes, all latent and found by reading (DA:803–839):
    * `b694ca42b`: buffers freed under a live read;
    * `51e470a47`: a lost completion parks a wait forever;
    * `56fa4e4a8`: a panic introduced by the previous fix;
    * `8400bd236`: the kernel writing into a buffer already handed off;
    * `c495e550d` and `572342ee7`.
* **Benefit.**
  * *Measured*, CPU and threads only, on three hosts with three answers (DA:160):
    * −45.4 % CPU per ask, cold 16 KiB, in the sandbox (DA:91);
    * a tie at depth 1 on the workstation;
    * 5 OS threads against 125–135 at 64 readers (DA:96).
  * Cloud container, cold: 28.8 against 19.1 µs p50 at 32 kB, and a tie at 163–503 kB (DA:686, 710).
  * The latency claim is retracted (DA:113). P0, the test on the production target, has never run (DA:784). Its pre-set rule is "a
    tie deletes the ring" (DA:458).
  * For the reader: microseconds against 13–200 ms of wire. It cannot be seen.
* **Simplest replacement.** The blocking pool (`--no-default-features`, or `WTPACS_READ_PATH=pool`, which exists today).
  * Lost: CPU per miss on some hosts, and threads at many concurrent cold sessions.
  * Gone with it: the `unsafe`, the seccomp profile, the memlock sizing and the defect class.
* **Experiment.** P0 at reduced scale, no build needed: on a non-burstable VM, `WTPACS_READ_PATH=auto` against `pool` interleaved,
  64 cold tile sessions at depth 4 behind a 100 Mbit/s relay. Measure CPU per session and threads.

### 7. Four tile slots (`TILE_SLOTS = 4`, `read_path.rs:25`)
* **What it does.** It reads the current frame and up to three named upcoming frames at once.
* **Cost.**
  * About 225 lines (`read`, `free_slot`, `begin`, `escalate`, `wait`) and about 10 tests.
  * Four fixes:
    * `e55ae9343`: a jump waited on an abandoned read-ahead;
    * `69fc8f349`: a cancelled read made the next read of that frame panic;
    * `51e470a47`: an empty-slot panic;
    * `1c75d3a27`: an idle session held "1–29 MB a session" (DA:749).
* **Benefit.**
  * *Measured* on loopback, cold 16 KiB: "+73.8 % asks/s, 12/12 … 16 missing tiles 1.14 → 0.62 ms" (DA:98).
  * On the workstation, cold depth 4: −42.1 % p50, 816.6 → 470.6 µs (DA:1571).
  * Warm: a tie everywhere.
  * `docs/levers.md:45` already classes it "premise (link band …)".
  * For the reader: about 0.5 ms per 16 cold tiles against tens of milliseconds a frame on the wire. *Predicted tie* (DA:786),
    unmeasured.
* **Simplest replacement.** One slot (a constructor argument), keeping the planner's pipelining. Lost: about 0.5 ms per 16 cold
  tiles, server-side. Most of the defect class goes with it.
* **Experiment.** DA §9 #3 as written: 1 slot against 4 through the relay at 20 Mbit/s, 50 ms and 1 % loss, cold, client depth 4.
  Measure the client's tile p50 and p99.

### 8. The slow-start restart (`--congestion cubic-restart`, S2; `restart.rs`)
* **What it does.** After 4 round trips with no acknowledgement, a loss that predates the silence restarts Cubic's slow start
  instead of halving the window.
* **Cost.**
  * 148 lines and 13 unit tests. `cubic-classify` wraps it.
  * Three fixes:
    * `d629a5439`: "the silence outlives the ack that closed it";
    * `fe9994edd`;
    * `60e0a6372`: "its idle-spell misfire fixed", a +491.5 ms misfire.
* **Benefit.**
  * *Measured* on the relay (80 ms, 20 Mbit/s, 1 500-packet queue): "4.6–6.6 s off every dropped blink" (TC:2016–2019).
  * A held blink, which the document treats as a radio's likelier behaviour, gives no event, so the restart has nothing to do
    (TC:1999–2000).
  * "Which model a radio follows is unverified" (TC:2003–2005).
  * Opt-in since `bbr` became the default (2026-12-11), so it is not on a reader's path.
* **Simplest replacement.** Delete it, keeping plain `cubic` as the fallback controller. Lost: about 5 s per dropped-blink fill, on
  the relay's model only.
* **Experiment.** On a phone, walk from Wi-Fi to LTE, or into a lift, during a fill, and count the server's congestion events and lost
  datagrams. Zero means the radio holds, and this has no target.

### 9. The frame buffer pool (`frame_pool.rs`, `POOL_CAP = 64`, one process-wide mutex)
* **What it does.** A frame's buffer goes to quinn and comes back to a shared pool when the peer acknowledges it.
* **Cost.** 88 lines and 5 tests. It is the reuse in the idle-RSS defect (`1c75d3a27`). At rest after 16 sessions it holds
  "~800 MB at 16 MB, ~230 MB at 4 MB, ~40 MB at 250 kB" frames (DA:1614).
* **Benefit.**
  * *Measured* on loopback, 2 server cores, against the old copy-twice path: −3 to −8 % CPU per ask (DA:165, TC:2246–2251). That
    figure includes the removed second copy.
  * Against a fresh allocation: +8.4 % CPU at 16 MB frames, and a tie at a 64 MiB cap (DA:1616–1618).
  * "the shared shape buys the invariant, not speed" (TC:2226). The invariant, process-private bytes, comes from the copy, which
    `Bytes::from(vec)` keeps.
* **Simplest replacement.** A fresh `Vec` a frame. Lost: at most a few % CPU per ask. Gone: one global lock, and the memory at
  rest.
* **Experiment.** A `POOL_CAP = 0` arm against the default, interleaved, 16 sessions at 32–500 kB frames. Measure CPU per frame and
  RSS at rest. This arm was never isolated.

### 10. The WebSocket carrier (`--websocket`, S3; on in every deploy)
* **What it does.** It carries the same envelopes over TCP and TLS, for a network that blocks UDP.
* **Cost.**
  * `websocket.rs`, about 190 lines, the `Link::WebSocket` arm, and 10 tests.
  * Its own constants: `CHUNK`, a `HANDSHAKE` of 10 s, `KEEPALIVE`, `ACCEPT_RETRY`.
  * Fixes: T7, a vanished peer held its session for ever; T8, the accept loop spun out of descriptors (`c1c1486c7`); B7, a flake
    (`5f5568468`); and `7b3e9bdb1`, reverted by `a1283d385`.
* **Benefit.**
  * *Source*, a 2016 report: "3–5 % of networks impair UDP". *Measured*: a swallowed UDP dial costs 4 s
    (`docs/transport/design.md:122–123`).
  * Fill and scroll tie at 90 Mbit/s on the relay. Never measured on a phone, nor the UDP failure rate in the field.
  * `HANDSHAKE` 10 s: "untested … against a slow link's TLS handshake" (`docs/defaults.md:67`). That is a risk to exactly the
    reader it serves.
* **Simplest replacement.** QUIC only. Lost: the readers behind UDP-blocking networks, a share not measured here. It guards a dead
  session, so it is judged by that failure.
* **Experiment.** One WebSocket dial at 300 ms round trip and 3 % loss against the 10 s bound, and the field UDP-failure rate the
  design names.

### 11. The GSO cap patch (`patches/quinn-0.11.11-mtu-gso.patch`, 31 lines)
* **What it does.** It lets quinn hand the kernel up to 24 datagrams in one `sendmsg` (stock: 10).
* **Cost.**
  * The patch.
  * A patched-crate build that downloads and checksums the crates.io tarball at build time (`scripts/patch_crate.sh`, 61 lines,
    shared by all three patches; 3 `patched/` manifests).
  * `server/tests/gso_cap.rs`, 128 lines.
  * A rebase at every quinn bump.
* **Benefit.**
  * *Measured* on loopback, 2 server cores: −16 to −21 % CPU per ask, 6/6 (TC:2196). That is sessions per core.
  * TC:2193 itself: "None of this is a lever a lossy link cares about".
  * At the uncapped 45, p99 went 2.2 → 27.8 ms in one cell, which is why the cap is 24.
* **Simplest replacement.** Stock quinn. Lost: about a fifth of the CPU per ask, at scale. Whether that matters depends on the
  sessions a host must hold, which is not measured (item 14).
* **Experiment.** None for the number. Upstream quinn-rs/quinn#2189 would remove the patch.

### 12. The health probe (`series-probe`, ALPN `wt-pacs-probe`)
* **What it does.** It completes a handshake every 2 s, as the compose healthcheck.
* **Cost.** A 115-line binary, about 7 lines in `server.rs`, 5 tests (`server/tests/probe.rs`). Review blocker B1 (`84b47713c`):
  the probe refused `PUBLISH_ADDR=0.0.0.0`, so web never started. Fixed in `f90682bce`.
* **Benefit.**
  * *Measured* in Docker: a stopped server is "unhealthy after 53 s", and healthy 3 s after it resumes (`deploy/README.md:806–820`).
  * But "What restarts an unhealthy server: nothing, today" (`:822`). It does not see the frame path either: store reads, the ring,
    a session stuck mid-serve.
  * Its one effect: `web` waits for a live server.
* **Simplest replacement.** The earlier `test -s` on the transport file. Lost: a hung server then passes the check.
* **Experiment.** None. What it earns depends on a decision: does anything act on the unhealthy state?

### 13. The 2-second finish grace (`link.rs:114–125`, `server.rs:494–519`)
* **What it does.** When a session ends, the server waits up to 2 s for its per-frame streams to be acknowledged before dropping
  them.
* **Cost.** About 15 lines and 1 test (`server.rs:748`). The 2 s has no evidence of its own.
* **Benefit.** None on file for the grace itself. The `JoinSet` beside it has evidence: it lifted per-frame streams from 7.00 to
  8.0 Mbit/s on the emulated 10 Mbit/s, 60 ms link (`docs/adr/stream-shape.md:500–505`). It guards data loss (*theory*): the last
  frames of a fill on a slow link.
* **Simplest replacement.** No wait. Lost, by theory: a truncated last frame.
* **Experiment.** On a 200 ms relay, a client that ends its session right after its last ask. Count the missing envelopes with the
  grace at 0 and at 2 s.

### 14. Admission: 256 sessions, 16 a client, Retry from half (`admission.rs`)
* **What it does.** It refuses dials past the bounds before their handshake. Once the server is half full, an unproved address
  must answer a QUIC Retry first.
* **Cost.**
  * About 75 lines, 2 flags, 6 unit tests and 2 end-to-end tests.
  * One extra round trip for every first dial while the server is crowded.
  * Fixes: four single-Initial relays held a four-place server for 30 s (closed by the Retry rule); `99caa46db` lowered the
    defaults. Release CI went red because Chromium 141 holds a closed page's session for 30 s (`admission.md:188–205`).
* **Benefit.**
  * It guards a dead server against one client (security), so it is judged by that failure, not by speed.
  * The numbers themselves: "Both numbers are **guesses**: nothing here measured where a host runs out" (`admission.md:30`).
  * An open costs a tie unloaded, and +0.2 ms crowded on loopback (`:129–130`).
  * Not measured: every reader behind one IPv4 NAT (a hospital, a carrier) shares 16 places. Under rootless podman every reader is
    one key (`deploy/README.md:399–401`).
* **Simplest replacement.** None for the guard. The numbers are what is in doubt.
* **Experiment.** The thousand-stalled-sessions run (TC §9 item 9), sized on the deploy host. It also prices items 6, 9 and 11.

### 15. The digest pairing (`series_tree.rs:122–134`, `:205–207`)
* **What it does.** If the URL carries `?digest=`, the server reopens the series once and then refuses with "changed".
* **Cost.** About 12 lines and 1 test.
* **Benefit.** None today: `pairs(_store, digest)` is `digest.is_none()`, because "a v1 bundle carries no digest"
  (`docs/adr/serving-by-uid.md:152–155`). Every digest is refused, after a wasted reopen. It is a placeholder for a v2 bundle that
  is not built.
* **Simplest replacement.** Refuse a digest at once. Lost: nothing.
* **Experiment.** None needed.

## The rest, one line each

**Questioned, with a small cost:**
* **`migration(true)`** (`server.rs:293`). 1 line. Browsers do not migrate (`docs/ARCHITECTURE.md:1631`), and quinn's server
  default is believed to be true already: *unverified here*, settle by reading quinn-proto 0.11.19's `ServerConfig`.
* **`ASKS_AHEAD = 8`** (`planner.rs:7`). The tile reader uses 3 names. Names 4–7 matter only under the not-adopted
  `--advise-tile-names`. `TILE_SLOTS` would lose nothing measured.
* **One store a series** (`SeriesTree`, about 110 lines). It earns an fd and 0.5–1.6 KB of index a session at the product's series
  sizes (*derived*, DA:393, 729). The inode check inside it guards correctness (a republished series), and would stay either way.
* **The default controller `bbr`** (`tuning.rs:15`). A choice, not a mechanism. On the one real Wi-Fi evening, "`cubic-restart` was
  faster on this Wi-Fi in 9 of 10 quads" (TC:386). That was the shared-stream era, and it is not re-measured under ranked streams.
  Already open as T1.

**Pays, on measured evidence:**
* **The SETTINGS in the first flight** (`patches/wtransport-0.7.2-settings-in-handshake.patch`, 140 lines). *Measured*: Chrome's dial
  2.14–2.49 round trips against 3.15–3.55, 8/8 rounds, and the session 77–86 ms sooner at 80 ms through nginx
  (`docs/transport/upstream-wtransport-settings.md:30–48`). A reader feels this on every open.
* **The probe in every space** (8 lines). It removes the round trip the SETTINGS patch lost when the first flight is lost: Chrome
  1 249 against 1 414 ms, 7/7 (`docs/ARCHITECTURE.md:1560–1575`).
* **The opening ask** (S5, with the `ControlStream::Coming` state). −1.06 to −1.52 round trips to the first frame
  (`docs/ARCHITECTURE.md:1495–1498`), relay, Chromium.
* **Ranked per-frame streams** (`link.rs`). Jump ×0.15 on LOSS and ×0.57 on LTE (`docs/adr/stream-shape.md` §Asks first), relay
  only. Without the fill order, ×5.76 at p95 on a cloud path (`:537`).
* **The ask-reader task.** It removes a cancel-safety desync (`docs/adr/frame-framing-and-loop-shape.md:282`), and gives +73.8 %
  asks/s cold.
* **Graceful stop.** It measured 253–269 ms in 70 stops (`deploy/README.md:479`). Without it the client learns of a restart only from
  silence.
* **`ACCEPT_RETRY`**: 10 WARNs a second against about 470 000 when descriptors run out (`docs/WIRE.md:426–430`).
* **`FILL_WINDOW`**: misses fell from 59–66 % to 0.7–1.1 % at stock read-ahead (DA:102). That is device efficiency across many fills.
* **The inline page-cache hit** (`RWF_NOWAIT`, about 70 lines). 2.5× CPU per warm frame (DA:94), and the trap gate keeps the ring off
  where it is refused (+131 to +142 % on hits without it, DA:1287).

**Pays by the failure it stops (security, correctness, data loss, a dead session):**
* The origin check, a MUST in the WebTransport draft.
* The 64 KiB FoD cap and the 64 MiB envelope cap: an allocation denial of service. The 16 MiB frame cap was a real defect,
  `91015fdfb`.
* The planner's range checks.
* A stop on one stream declines that frame only (`8889c21fc`: one undecodable frame used to end the session).
* The series-name validation (path traversal), and Busy on EMFILE.
* The SBND v1 parse checks, and the writer's `.partial`/fsync/rename.
* The drain-before-free while the ring exists.
* Refusal codes a page can read.
* The goodbye classification: a disk failure must not log as a client leaving (cloud row 123).
* `common/from-disk`, whose read-back comes from the device.
* `WTPACS_READ_PATH` as the ring's kill switch.

**Operator signal, cheap:** the `session path` line, the `session reads` line, and the banner keys that `lab/` reads.

## For the owner, in plain words

I read every part of the server and asked of each one: if it were gone, would a radiologist or an operator notice? On a phone, a
picture takes tens to hundreds of milliseconds to cross the air. The disk tricks save fractions of a millisecond. So the
disk-reading machinery is about how many readers one server can hold, never about how fast a picture appears.

Five things cost code and earn nothing in the product today, and could go without anyone noticing:
* a quinn patch for a flag that is off, which you passed over on 2026-10-14 for a one-line setting;
* a congestion variant that failed its own test;
* a planner set that only a lab switch uses;
* lab fields compiled into the product's types;
* the raw-QUIC protocol for the paused native client.

Three are bigger and only an experiment can settle them: the io_uring ring (about 280 lines, unsafe code, six fixed bugs, a seccomp
exception, and its one test on the real target never run), the four tile slots, and the shared buffer pool. Each of those
experiments needs no new code, only a run that interleaves the two settings that already exist. The thousand-stalled-sessions run
would price several of these at once, because it says how many readers a host must hold.

What clearly pays: the two handshake patches and the opening ask (each about one round trip off every open), the ranked streams
(on emulated links only), and every guard against bad input, lost data or a dead session.

Nothing here has been measured on a phone over cellular. Every speed number is from loopback, an emulated link, or one home Wi-Fi
evening.
