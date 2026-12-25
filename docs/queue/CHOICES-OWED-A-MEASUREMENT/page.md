# What waits for a measurement: items 8, 9, 10, 12, 13, 17 and 31

*CHOICES-OWED-A-MEASUREMENT, 2026-12-25, a reading: nothing run.* The items are `docs/queue/what-stays-list.md`'s (this
branch). Code read at `claude/release-v0` `9c7399ff8` (PR 861 and PR 803 in it, both checked with `git merge-base
--is-ancestor`); quinn-proto 0.11.19's source from crates.io (the version `Cargo.lock` pins; `patched/quinn-proto` holds
only patches). Labels: *source* (a line quoted), *derived* (arithmetic or reading from sources), *theory*, *measured*
(someone's run, cited). For each item: does it still exist, what each outcome changes for a reader or the server, does
theory answer it, and if not, who owns the run.

| item | answered by | recommendation | row |
| --- | --- | --- | --- |
| 8 throttle | theory | keep | none |
| 8 range pass | theory: no reader runs it | move `finish` beside its only users (the stand-in decoder, parity) | none; the owner's answer |
| 8 deferred GL start | theory: its stated reason is gone | call `startPainter` directly, timed by the standing check of a product change | none; the owner's answer |
| 9 controllers | owned: §Sitting C | run C on an image that holds PR 803 | SITTING-C-IMAGE-AFTER-BOUND-FIX |
| 10 initial window | theory: the proposal predates `bbr` | (b), behind `lab-levers`; its words corrected | INITIAL-WINDOW-WORDS-UNDER-BBR |
| 10 keep-alive | ~~half: the wait by theory, the energy not~~ *corrected 12-25:* for Chromium, theory (it pings); for the native client, a phone cell | keep the flag, unset in the deploy; the native client's own keep-alive in a phone cell | KEEP-ALIVE-IDLE-CELL, re-scoped by KEEP-ALIVE-IDLE-CELL-FIX |
| 12, 13 readers, slots | owned: DISK-READERS-PLAN's protocol, unscheduled | run its forced regime on two runners now | DISK-READERS-FORCED-ON-RUNNERS |
| 17 `end_stream` | theory: no reason left | remove it; retire the wake arm | none; the owner's answer |
| 31 SELinux | no measurement decides it | follows 12; if the ring stays, the module | none |

## 8. The throttle, the range pass, the deferred GL start

All three exist at `9c7399ff8` (the list had not found two of them).

* **The 100 ms throttle** (`client/view/view-worker.js:11`, `:34`: `progress ??= setTimeout(flush, PROGRESS_MS)`). With
  it the page's main thread hears at most 10 progress messages a second during a fill; without it, one a frame
  (*derived*). Removing it saves about 12 lines and moves the cost from one bounded by time to one bounded by frames: a
  1 000-frame cine sends 1 000 messages instead of about 10 a second of fill. *Theory answers it:* the throttle buys a
  bound for 12 lines, and its only measured harm (the check flake, `c38442ccb`) is fixed. **Keep; no run.** The
  skeptic's run (throttle on and off, the page's main-thread busy time) could only confirm a bound that holds by
  construction.
* **The JS range pass** (`client/decode/htj2k.js:11` `finish`). It runs only where the decoder has no `getRange`:
  `htj2k.js:79` `dec.getRange ? dec.getRange() : finish(...)`. Our build has one
  (`client/decode/wasm/openjph/htj2k_decoder.cpp:218`, `.function("getRange", ...)`). So no reader runs it; its users
  are the package stand-in, `lab/decode-bench/parity.mjs:9` ("The product's own range pass") and
  `htj2k.test.mjs`. *Theory answers it:* nothing a reader runs changes, so no timing applies. **Recommended:** move
  `finish` to the lab beside parity and drop the fallback, so a decoder without `getRange` fails by name. **The owner
  decides.**
* **The deferred GL start** (`view-worker.js:95–96`: "A task later, so the dial has been posted: connect posts it after a
  microtask." then `setTimeout(() => startPainter(gl.canvas))`). Its reason is gone. `connect` uses
  `DownloaderClient.join`, whose dial is empty (`client/transport/consumer.js:91–93`: `#open(opts, () => {})`, "A
  downloader the page already started and dialled"). The deferral now only puts the WebGL2 context's creation one task
  later than the port's handshake. *Theory:* the first picture needs both the context and a frame, so one task's order
  between them predicts a tie. **Recommended:** call `startPainter` directly and drop the stale line. As with any product
  change, it is timed interleaved on the first picture (the standing rule of `queue-2026-11-30.md`), and that check is
  the change's own row, not a run row of this page. **The owner decides.**

## 9. The congestion controllers

**Owned by §Sitting C** of `docs/queue/PHONE-SHORT-SITTING/page.md`: the product's viewer on the phone, `bbr`,
`cubic-restart` and `bbr-bound`, 12 pairs on Wi-Fi and then on mobile. Its rule was fixed before any row (ledger
`3d48a6e8f`, PHONE-CONTROLLER-CELL-FIX-REVIEW "ready to merge"), and its tools are in the release (PR 653, merged
12-23). PHONE-SITTING-3-SHEET puts it second.

**Found:** the cell's server is image B5 (§Sitting C: "one image (B5)"; §Builds: "run 50968218403 (`0e3174c89`, dev
features)"). PR 803, the loss bound's fix ("A round closes only once it has delivered the window's floor",
BBR-START-UNDER-BOUND-FIX), merged into the release at 17:11 UTC today, and `0e3174c89` does not contain it. Run as
written, the `bbr-bound` arm would measure the bound with its known defect, and its verdict would speak for code the
release no longer has. **Action:** SITTING-C-IMAGE-AFTER-BOUND-FIX (appended). It builds sitting C's image from the
release with PR 803, re-pushes §Sitting C and §Builds with the new run and checksums, and changes nothing in the rule.
No run row: the run is the sitting's.

## 10. `--initial-window-bytes` and `--keep-alive-interval-ms`

* **The initial window.** The flag's comment (`server/src/transport/tuning.rs`: "quinn's own is 12 000. 38 400 is
  proposed") and `docs/defaults.md` ("quinn's 12 000") are Cubic's numbers. *Source,* quinn-proto 0.11.19:
  `congestion/cubic.rs:266` `initial_window: 14720.clamp(2 * BASE_DATAGRAM_SIZE, 10 * BASE_DATAGRAM_SIZE)`, which is
  12 000 with `BASE_DATAGRAM_SIZE: u64 = 1200` (`congestion.rs:105`); `congestion/bbr/mod.rs:534` `initial_window:
  K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE` with `K_MAX_INITIAL_CONGESTION_WINDOW: u64 = 200` (`:648`), so
  240 000. `tuning.rs:30–32` sets the flag's value on both. `bbr` has been the default since 2026-12-11
  (`docs/transport/design.md` §Decided). The proposal's evidence (38 400 against 12 000, −26 to −38 %,
  `link-conditions.md` §3) was measured under Cubic. *Derived:* under today's default, setting the proposed 38 400 cuts
  the start to 0.16 of today's. *Theory answers it:* the proposal does not carry to `bbr`. The opening ask's push already
  warms a fill's session (`link-conditions.md` §3, "the default stands"). **Recommended: (b), behind `lab-levers`.**
  The wrong words are a defect an operator could act on, so INITIAL-WINDOW-WORDS-UNDER-BBR (appended) corrects the
  comment, `defaults.md` and the proposal's line in place, whatever the owner answers.
* **The keep-alive.** With it off, a session idle past the idle timeout closes. quinn-proto 0.11.19's default is 30 s
  (*source*, `config/transport.rs:376` `max_idle_timeout: Some(VarInt(30_000))`; `:392` `keep_alive_interval: None`),
  and the deploy sets neither (`deploy/` searched); Chromium advertises 30 s too (`docs/adr/transport-idle-sessions.md`,
  *measured*). The page then dials only when something is owed: `downloader.js` `resume`,
  `if (closed || (!idle && wanted.size === 0 && owedAsks().length === 0)) return;`. ~~So after a read longer than about
  30 s, the next network ask waits a whole dial. Since PR 861 that includes *Lossless* on the one session.~~
  *Corrected 2026-12-25 (KEEP-ALIVE-IDLE-CELL-FIX):* not for Chromium. It pings every 15 s while a stream is open
  (*source*, QUICHE `quic_ping_manager.cc` "Clients send 15s PINGs to avoid NATs from timing out."; *measured*, the ADR
  §What a real Chromium does, and at the deployed 30 s with no server flag, 45 s and 180 s alive, Chromium 159,
  `docs/adr/transport-idle-sessions.md` on `claude/keep-alive-idle-cell`), and every packet quinn receives resets its
  keep-alive, so the server's flag sends nothing for it. The claim holds for the native client, which does not ping
  (`client/native/src/transport.rs`, quinn's default) and redials. *Theory:* a
  dial is the QUIC handshake and WebTransport's CONNECT, at least two round trips, before the first frame's bytes. With
  a server keep-alive every 20 s the session lives, at about 75 KB of server memory an idle session (*measured*, the
  ADR's table). On a phone, each keep-alive wakes the radio. *Not answered:* what that costs a phone's battery over a
  reading session. No container can measure it, and no phone cell owns it (§The phone: one sitting and
  PHONE-SITTING-3-SHEET read). The keep-alive cells of sitting N are about migration, not idle reading. **Recommended:
  keep the flag in the default build**: it is the only lever a browser session has (the ADR: "the WebTransport API
  exposes no keep-alive knob"). Set it in the deploy, or not, by KEEP-ALIVE-IDLE-CELL (appended): a phone cell's
  protocol, run in a sitting. *Corrected 2026-12-25:* for Chromium the flag is moot (above), so it stays unset in the
  deploy; the cell is re-scoped onto the native client's own `keep_alive_interval` against its redial
  (`docs/transport/evidence/keep-alive-on-a-phone.md` on `claude/keep-alive-idle-cell`).

## 12 and 13. Ring or pool; four reads or one

**Owned by DISK-READERS-PLAN.** Its protocol is pre-registered in `docs/disk-access/evidence/asked-frame-readers.md`
(`claude/disk-readers` `461b927e0`, PR 648, "ready to merge" by DISK-READERS-PLAN-FIX-2-REVIEW). It has a 2×2 of pool
and ring, one slot and four, with A/As, one command a host, and the outcomes table that decides both items. **Nothing
has run.** Its hosts are "the coordinator schedules them; none is this row's": a workstation with NVMe, the lab host,
and an ARM cloud host. This file runs nothing on the lab host. *Theory* (the page's prediction 1) has no device in the
forced regime: "wait a tie for every contrast at 16 sessions and over; ring against pool on CPU a frame a tie or ring
lower by ≤ ~9 %; threads: pool arms rise with sessions, ring arms flat". A standard runner can test that now, as
written. **Action:** DISK-READERS-FORCED-ON-RUNNERS (appended), the forced regime on one x64 and one arm64 standard
runner. It settles the mechanism half, CPU a frame and threads, on two machines. The device half (past RAM) stays with
the protocol's named hosts: a runner's disk and RAM are below the "~100 GiB on 16 GiB of RAM" the past-RAM series
needs.

## 17. `end_stream`

**No reason left.** No product client sends it: `git grep` finds no `endStream` call in `client/transport/`. The
contract keeps it optional (`client/contract/clauses.ts:25` `endStream?()`), and the telemetry parser only reads it.
The one sender was the wake arm, `lab/proposals/r3_arm.sh`. Its patch targets `controller.exactClient?.wake()`, and
since PR 861 there is no `exactClient` (no match in `client/`), so the arm can no longer apply: its `assert
s.count(old) == 1` fails. *Derived:* the wake cannot move to the one session on `end_stream` either. `docs/WIRE.md` row
`end_stream`: "ends a running fill at the next frame boundary". A press during a fill would stop the fill the reader is
waiting on, where on the second session it ended nothing. ~~After a read of more than about 30 s the one session is
closed anyway (item 10), so a wake has nothing to wake.~~ *Corrected 2026-12-25:* a Chromium session is not closed by a
read (item 10's correction); the verdict stands without it, since on the one session an `end_stream` would end the fill
the reader waits on. **Recommended:** remove `end_stream` from the wire
(`FodMsg::EndStream`, `Command::EndStream`, their tests, the contract clause, the parser's branch, the `WIRE.md` row),
and retire `r3_arm.sh` and `wake-before-lossless.md`'s owed phone run with a dated line. Any wake question is now
item 10's keep-alive. **The owner decides;** no run.

## 31. The SELinux module or `label=disable`

No measurement chooses between them. `label=disable` drops SELinux's separation for the whole container. The module
grants only `io_uring { allowed }` (`deploy/wtpacs_io_uring.te:1`, "and nothing else") (*theory*, the narrower grant).
The question exists only while the ring does: it **follows items 12 and 13**. If the ring goes, both go. If it stays,
**recommended:** the module, loaded once on an SELinux-enforcing machine by the owner (it is "untried"). No
standard runner enforces SELinux.

## Limits

A reading of one commit and one quinn version. Nothing was run, timed or built. Each recommendation is the page's;
every owner decision stays the owner's. Fixtures and hosts of the cited measurements are as their pages name them.

## For the owner, in plain words

Of the seven choices, four need no measurement. The 100 ms progress throttle should stay: it caps how often the
worker talks to the page, and that cap costs a dozen lines. The JavaScript range pass never runs for a reader, because
our decoder computes the range itself, so it can move to the lab. The delayed GPU start was waiting for a dial that the
page now makes before the worker starts. It can go, with the usual timing check. `end_stream`, the "stop this fill"
message, is sent by no client. Its only user was an experiment that woke a second connection before *Lossless*, and
that connection no longer exists. On the single connection the same message would cancel the reader's own fill, so it
should be removed. The SELinux choice only matters if the io_uring reader stays.

Three need work. The phone sitting that compares congestion controllers was set to use a server image from 12-22. That
image is missing today's fix to the loss-bounded BBR, so the image must be rebuilt first, or the sitting would judge
code we no longer ship. The "38 400-byte start" proposal was measured when Cubic was the default. With BBR, the server
already starts at 240 000 bytes, so following the flag's own comment would make the start slower. The comment and
`docs/defaults.md` are corrected, and the flag can become lab-only. The disk readers' protocol is written and
reviewed but has never run. One row now runs its CPU-and-threads half on two GitHub machines. The disk half needs
real storage, which you or the coordinator schedule.

~~One is a trade only a phone can size: the server keep-alive. Without it, a reader who looks at one image for more than
about 30 seconds finds the connection closed. The next network ask, *Lossless* included, then waits a fresh connection
of at least two round trips. With it, the phone's radio wakes every 20 seconds. A phone cell is written to measure
that cost before you decide.~~
*Corrected 2026-12-25:* one is a trade only a phone can size, but not the server's. Chrome keeps a quiet connection
alive by itself, every 15 seconds, and our server then sends nothing of its own, so the server keep-alive changes nothing
for Chrome and stays off. Our native client is the one that lets a quiet connection go and pays a new connection on the
next image; whether it should keep its own connection alive, at the price of waking the phone's radio, is the phone
cell now written for it.
