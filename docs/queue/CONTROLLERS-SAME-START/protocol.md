# CONTROLLERS-SAME-START: the protocol (pre-registered 2026-12-27, by the worker running the row, before any counted visit)

**Decision.** Which congestion controller the demo runs, for the fastest load and steps; the server's cost is reported, not weighed. The two
arms that lose least go to a short phone sitting on mobile data and on Wi-Fi (`docs/queue/PHONE-SITTING-C.md`, restated after the run).
* One arm loses nothing anywhere: it is the demo's, and it and the runner-up go to the phone.
* Each arm loses somewhere: the two with the fewest losses (rule below) go to the phone; the table says where each loses and by how much.
* Two arms tie everywhere: either serves the demo; the phone separates them.
No default changes in this row.

**Arms** (one build: the server and client of `claude/release-next` `edf816bd5`, built from the rig tree `claude/first-flight-pause-short-queue`
`751595282`, whose `server/`, `client/`, `Cargo.*` are byte-identical to `edf816bd5`; `series-server --release`; page `server/dev-server.py`, client `ts`):
`B` = `--congestion bbr --initial-window-bytes 240000`; `BB` = `--congestion bbr-bound --initial-window-bytes 240000`;
`C` = `--congestion cubic-restart --initial-window-bytes 240000`; `C12` = `--congestion cubic-restart` (its own 12 000 B, today's candidate).
Each row carries its server's banner (`transport=initial_window=…,congestion=…`); an arm is proved by it, read by the review.

**Tool.** `lab/controllers-same-start/run.mjs` on `claude/controllers-same-start` (`lab/release-whole/run.mjs` with this row's links and cells,
the relay's queue sojourn and the server's processor time per visit). Relay: `lab/scripts/link_impair.py` of the rig tree with
`claude/relay-bytes-balance` `b934dbec1` merged in locally (blob `282dc79ef`: the `--queue-pkts` fix of FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-FIX and the
sent-bytes line of RELAY-BYTES-BALANCE). Series: `lab/release-whole/fixture.py --frames 16`, seed 7: 16 frames of 1024×1024 12-bit, lossless
HTJ2K by OpenJPH 0.31.0 `c68064d0e`, 15 465 755 B (~0.97 MB a frame); 16 frames, not 64, so a fill under 1 % loss ends inside the visit's 90 s wait.
Headless Chromium, 1024×768, one visit = its own server, relay, page host and browser.

**Links** (down / up kbit/s, one-way ms each way, queue; all at or under 35 Mbit/s, this host's ceiling near 41):
`ord` 30 000 / 10 000, 13 ms, 100 ms of the rate (375 kB); `deep` the same behind 725 ms (2.7 MB);
`w3d` and `w4d` the recorded driving windows W3 (LTE 2012, 15–45 s, mean 7.6 Mbit/s) and W4 (5G↔LTE 2020, 340–400 s, mean 7.4 Mbit/s) of
`lab/controller-tests/run.mjs`, up 10 000, 13 ms, behind 689 000 and 671 000 B (≈ 725 ms at the window's mean, as CONTROLLER-TESTS ran them);
`wifi` 35 000 / 35 000, 5 ms, 100 ms, with 4 ms of ordered jitter each way (*assumed* Wi-Fi-like: bunched arrivals and ACKs, no loss);
`l01`, `l05`, `l1`: `ord` with 0.1, 0.5 and 1 % iid loss. The first check of a 240 000 B start under `cubic-restart` with random loss is `l01`–`l1`.

**Cells** (the product's viewer). `open`: first picture (`firstMs`, from navigation) and the fill (the status line's `fill`).
`jump`: `End` 500 ms after the first picture, the wait to the last frame shown. `scroll`: one `ArrowDown` every 1.2 frame-times of the link's
mean rate (ord 309 ms, w3d ≈ 1 215, w4d ≈ 1 250, wifi 265), steps shown before the next press, and the wait at the stop;
`flick`: the same at 0.4 frame-times (ord 103, wifi 88). `pause`: `?preset=on-demand`, the first picture, 12 s of nothing, then `End`: the wait for that one frame.
Read on every visit: bytes sent per byte needed (relay accepted + dropped ÷ the frames shown), the bottleneck queue's sojourn p50 and p99 (the
server→client flow with the most packets), the server's user + system processor time (`/proc/<pid>/stat`), the relay's self-timing.

**Order.** Links in the order above, all of one link before the next. Per link 6 rounds; each round all 20 (arm, cell) visits shuffled by
Fisher–Yates on SHA-256 of `controllers-same-start-2026-12-27/<link>/<round>`; the relay's loss seed is round + 1. A run cut short resumes at the first
missing visit. One smoke round (w3d, B and C, seed `smoke`) ran to check the tool before this push and is **not counted**; its rows are kept beside
the counted ones and named so.

**The smallest difference the rounds can show** (*measured* spread of earlier rows on this build or the one before it: FIRST-PICTURE-UNDER-CUBIC-RESTART's
`first-flight-cellular.jsonl`, FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE's `first-flight-pause-q50.jsonl`, CONTROLLER-TESTS' `rows-2026-12-26.jsonl`;
σ = 1.4826 × MAD of an arm's rounds in one cell, the median over cells; the bar is 2√2 σ, a paired difference at two σ, the larger file's):
opening and the step after the pause 5 % and 27 ms (pause's own 5.5 % from 4 cells, with opening's 27 ms floor); jump and the waits at a scroll's
stop 8.3 % and 61 ms; fill 3.3 % and 138 ms; steps on time 1 step. A difference counts past **both** the relative bar (of the better arm's median) and the
absolute one. The lossy links are noisier than the files the bars come from; the 5-of-6 rule is what guards them.

**Rule.** An arm **loses** a read on a link to another arm when its median paired (same round) difference is past the bar **and** it is worse in at
least 5 of 6 rounds (all but one of the paired rounds when a void leaves 5; fewer than 5 pairs, no verdict). A frame not exact, or the first picture
never shown, is a loss on one occurrence. A wait past 90 s counts as 90 s. **Winners** of a link's cell: the arms that lose no read there.
**For the phone:** the two arms with the fewest reads lost over all links; ties broken by fewer losses on `deep`, `w3d`, `w4d`, `wifi` (mobile first), then
by the lower median opening on `w4d`. `summary.py` on the rows is the verdict as written.

**Predictions** (*theory*, `docs/transport/controllers-in-code.md` §2.3, §3 and the earlier rows named; not measured here):
1. Opening: `B`, `BB`, `C` tie on every lossless link (one 240 000 B first flight); `C12` slower where the window, not the rate, sets the first
   frame: `ord`, `deep`, `wifi` by about 3–4 round trips (0.97 MB is 7 doublings from 12 000, 3 from 240 000; ≈ 80–110 ms at 26 ms), a tie on `w3d`, `w4d`
   (a frame is ≈ 1 s of the link's rate there).
2. Fill: a tie on the lossless links (link-bound, ≈ 4.1 s on `ord`). Under loss `B` fastest (loss does not move quinn's BBR); `C` and `C12` at
   Mathis's bound (1.22 MSS / (RTT √p), *derived*, 1 200 B, 26 ms): ≈ 14, 6.4, 4.5 Mbit/s, so fills ≈ 9, 19, 27 s against `B`'s ≈ 4.1; `BB` with `B` at 0.1 %,
   between `B` and `C` at 1 % (a round of ≈ 80 packets loses over 2 % about one round in five, *derived*, Poisson).
3. Jump and the scroll's stop wait: behind 725 ms (`deep`, `w3d`, `w4d`) `C` and `C12` fill the queue and a jump waits behind it: `B` and `BB` win
   (CONTROLLER-TESTS, measured: `cubic-restart` ×1.7–2.9 of `bbr`). Behind 100 ms (`ord`) and on `wifi`, `C` wins or ties (`bbr`'s window is ≈ 2 k BDP and
   overflows; FIRST-PICTURE: `bbr`'s jump 739 against 305 ms on its 103 Mbit/s link).
4. Steps on time: the steady scroll ties where the link keeps up; the fast one is link-bound and ties.
5. The step after 12 s: `C` and `C12` tie (an idle spell with nothing in flight is no silence to `restart.rs`, and quinn's Cubic keeps its window over
   idle), so the start does not reappear; `B` ties.
6. Bytes (reported): `B` over `C` on `ord` and `wifi`; `C` over `B` on `deep` (CONTROLLER-TESTS).
Refuted, each: 1 if `C12` does not lose the opening on `ord`; 2 if `B` does not win the fill on `l1`; 3 if `C` does not lose the jump on `deep`; 5 if `C12` loses the pause step to `C`.

**Not re-run.** No cell here is settled on this build already: FIRST-PICTURE-UNDER-CUBIC-RESTART and FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE measured opening,
jump, scroll and a pause on `edf816bd5`, but on a 103 Mbit/s, 100 ms link (and 10/32 packets), not these; CONTROLLER-TESTS ran `C` and `B` on `2c2fc1849`
(before the transport fixes of `claude/release-next`) and at their own starts. They are cited, not repeated.

**Limits, stated in advance.** One 4-core cloud container, headless Chromium, software WebGL, loopback below a userspace relay (exact to 50 Mbit/s,
`docs/rig-limits.md` §3); a visit whose relay self-timing p99 is over 1 ms is `void` and not counted; one synthetic series; recorded rates replayed, not
the radio; no phone. Container times compared only between these interleaved arms, never as a phone's.
