state: done
started: 2026-12-11 17:55 UTC
heartbeat: 2026-12-11 18:53 UTC
by: WmWDJSyZ
outputs: claude/bbr-filter-fix 0bb86f594 (from 2e159fb5d): M3 de7a4fe8b (the patch's app-limited test); M1 79498f021 (verdict.py prints every reading, verdict-1211.txt re-read, the trace's windowFirst); §7 corrected b1f2ded2d; the arms' rows, verdict-iw-1211.txt, banners-iw-1211.txt, bbr-cost.md §8, docs/lines/transport.md 50a392624; no PR (none named), nothing merged or adopted
## Resume
2026-12-11 18:53 UTC: done. `scripts/gate.sh --quick` OK in 877 s on `0bb86f594` (skipped, each named by the gate: the decoders' rebuild and absence checks, the audit, the DICOM ingest and native checks, the namespace test, Firefox, nginx); the patch's 4 tests run in the patched crate (`cargo test --lib every_sample`, 4 passed). Nothing to resume.
2026-12-11 18:45 UTC: run done (240 visits, 0 errors, 31 void), the verdict and §8 pushed (`claude/bbr-filter-fix` `50a392624`). Next: `scripts/gate.sh --quick` on the branch, then the Result, state done, DONE.log.
2026-12-11 18:08 UTC: rig built; frame 0 of `dbts_b1-q8-g8` read from its bundle's index: **467 835 B** (the rule's ~470 kB holds; median frame 462 928 B, 50 frames, 23.2 MB). Smoke (3 visits, DEEP18 J1, I12, I38, AB, not counted): banners `transport=initial_window=12000,congestion=bbr`, `...=38400...`, `transport=congestion=bbr`; first windows 12 134, 39 466, 241 066 B. Counted run started 18:07 UTC (the command above), rows to `lab/bbr-filter/rows-iw-1211.jsonl`, pushed as they land.
2026-12-11 18:03 UTC: the arms' rule committed (`50406d4fb`, 18:02:04 UTC), its scripts at `claude/bbr-filter-fix` `b1f2ded2d`; §7 corrected (M1, M2, m1, m2, n1, n2) there. Waiting on the rig's build (fixtures: aom, the ingest). Next: read frame 0's size from the fixture, then the run: `cd /home/user/bff && BIN=/home/user/bf/tgt/release/series-server TREE=/home/user/bf/client DIR=/home/user/bf/demo-series FORMS=LOSS,DEEP18,JIT CELLS=J1,J3,K,X ARMS=AB,AA,I12,I38 RUNS=5 OUT=/home/user/bff/lab/bbr-filter/rows-iw-1211.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/bbr-filter/run.mjs`; a resume adds FIRST=<next round>.
2026-12-11 17:59 UTC: M3 pushed (de7a4fe8b: `a_low_app_limited_sample_is_not_offered` in the carried patch, failing on Q1); M1 pushed (79498f021: `verdict.py` prints all 27 readings, `verdict-1211.txt` re-read: 2 unreadable, 5 on one visit; the trace's `windowFirst`). The rig building in /home/user/bf (`R=/home/user/bf A=<commit> bash lab/bbr-filter/build-rig.sh`). Next: the arms in `run.mjs`, the arms' theory and rule here, pushed before any row; then the run.
2026-12-11 17:55 UTC: claimed. Next: build the rig (`lab/bbr-filter/build-rig.sh`), write the arms' theory and rule into this file and push before any row, then M3's failing test, the run, M1, M2, m1, m2, n1, n2.
## Result

1. **B1, the owner's initial-window arms, run** (rule `50406d4fb` before the first row; 240 visits, 0 errors, 31 void): the
   release's `bbr` starts at quinn's 240 000 B (*source*); against 12 000 B (I12) and 38 400 B (I38) under the same `bbr`,
   **neither smaller start helps in any of its 39 readings or has fewer blown visits on any form** (Fisher p ≥ 0.20). Both
   **cost the first picture**: I12 9 of 12 readings, I38 11 of 12, pooled +87 to +462 ms (*measured*); I12 the exact frame
   too (×1.20-1.39). Verdict by the rule: **the 240 000 B start costs nothing measured here**. Firm differences held (banners;
   every first window within [W0, 2 W0]). Misses named: I38's first picture (predicted a tie), I12 on JIT (twice the
   prediction), the exact frame's cost (not predicted; *derived* after: its own quiet connection starts from W0 too).
2. **M1**: `verdict.py` prints every reading (27 for BBR-FILTER-FIX: 2 unreadable, 5 on one visit, a third cost JIT K jump
   ×2.53 on one AB visit), tested and mutated. **M2**: §7's cause labelled theory, its two alternatives named. **M3**: the
   patch's app-limited half tested, failing on Q1. m1 (JIT's own rises: 7-15 a void visit), m2 (the condition), n1 (`<` vs
   `>=`), n2 (the two-connection visit): `bbr-cost.md` §7 corrected in place, dated; §8 new; the transport line corrected.
3. **Fixtures and limits**: `dbts_b1-q8-g8` with `dbts_b1` (one DBT volume; frame 0 467 835 B, exact frames ~2.15 MB);
   the userspace relay's LOSS, DEEP18, JIT on one 4-vCPU container (servers and browser on CPUs 0-2, relay on 3), headless
   Chromium, software decode; 5 rounds, 3-5 kept visits a reading; the `telemetry` build in every arm; no host, phone or radio.
4. Owner decision: none asked; the default stays unset under `bbr` (240 000 B), which this run supports.

**For the owner, in plain words**: you asked whether the bigger first burst our server now sends (240 kB since BBR became the
default, against 12 kB before) costs anything. It does not, on these test links: the burst is spread out by quinn's pacing, so
it never overflows the link's queue by itself, and the lost bytes we have been chasing come later, from BBR's speed estimate,
not from the start. Starting smaller only made things slower: the first picture came 0.1 to 0.5 s later, and the exact
(lossless) frame later too, because each start has to grow its window round trip by round trip, and nothing was saved in
return. The three review fixes are also in: every timing the old rule defined is now printed (27, not 20), the explanation of
why the filter patch failed is called a theory until the log records round trips, and the patch's second half has a test.

## The initial-window arms: theory and rule (B1; written 2026-12-11 18:02 UTC, before any row)

**The question** (the owner, 12-11 17:00): since `bbr` became the release's default, a fresh connection starts at quinn's BBR
initial window, `K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE` = 200 × 1 200 = **240 000 B** (*source*, quinn-proto
0.11.19 `congestion/bbr/mod.rs`, `const K_MAX_INITIAL_CONGESTION_WINDOW: u64 = 200;`), not the 12 000 B of quinn's Cubic the
release ran before; the server's `--initial-window-bytes` overrides both (`server/src/transport/tuning.rs` `factory`). Does
the 240 000 B start cost anything, against 12 000 and 38 400 B under the same `bbr`?

**Theory, labelled.**
* *Source*: quinn paces every controller's window, BBR's included: tokens refill at `window * 1.25` per srtt, the burst
  capacity is `window * 2 ms / srtt`, clamped to 10-256 packets (`connection/pacing.rs`). In STARTUP BBR's window never falls
  and grows by each acknowledged byte (`calculate_cwnd`: `self.cwnd += bytes_acked`), so it doubles a round.
* *Derived* — **the first flight into a 200-packet queue at 20 Mbit/s** (LOSS, JIT): 240 000 B leave at 1.25 × 240 000 B per
  srtt. At LOSS's ~40 ms that is 7.5 MB/s against the link's 2.5 MB/s, so the queue peaks near 240 000 × (1 − 2.5/7.5) =
  160 kB, **133 of 200 packets**; at JIT's ~80 ms, 3.75 MB/s, a peak near 80 kB, **67 packets**; DEEP18's 800 ms FIFO holds
  1.8 MB. So the first flight alone overflows nothing (srtt taken from the handshake; an srtt still at quinn's initial 333 ms
  would pace it slower still). *Measured, the reviewed run's AB and AA visits* (`rows-1211.jsonl`): JIT's first loss came at
  0.92 s or later in 38 of 40 visits (several rounds in, not the first flight), DEEP18 had none; LOSS's at a median 87 ms is
  its random loss (GE 1 %, about 2 of the first 200 packets), not told apart from overflow.
* *Derived* — **the first picture**: frame 0 of `dbts_b1-q8-g8` is about 470 kB (`docs/client/evidence/ask-model.md`: keyframe
  0.470 MB; read from the fixture before the first row, below). From W0 the window sends W0, 2 W0, 4 W0 … a round until it
  passes the path's BDP (LOSS 100 kB, DEEP18 104 kB, JIT 200 kB), then the link binds. 240 000 B is past every BDP at once;
  12 000 B needs about 4 rounds to send 180 kB, 38 400 B about 2. So frame 0 arrives later by about **I12: +90 ms LOSS,
  +100 ms DEEP18, +250 ms JIT; I38: +40, +50, +120 ms**, i.e. +6.5 %, +6.5 %, +9.6 % (I12) and +3 %, +3 %, +5 % (I38) of the
  release's first picture (medians 1 375, 1 544, 2 591 ms, the reviewed run's AB and AA).
* *Derived*: the same 2-4 extra rounds are all a fill loses: ≤ 0.1-0.25 s of 3.6-6.3 s, under 5 %.
* *Theory*: the blow-ups (§2, §7: the estimate above 2× the link) come from samples made rounds later, not from the first
  flight, so the start leaves blown visits and bytes lost as they are. Named risk: a smaller start lengthens STARTUP by 2-4
  rounds and might end it at a different peak; not predicted either way.

**Predictions**: first picture: I12 **costs** on every form (above the 5 % floor), I38 a **tie** (within it); fill, jump, refill,
exact: **tie** for both; blown visits: **neither** fewer nor more on any form; the relay's overflow and lost bytes alike; the
first loss on JIT no earlier under I12, I38 than under AB.

**Arms** (one binary, this branch's rig: `telemetry lab-levers`, log.patch), all `--congestion bbr`, no `--bbr-every-sample`:
**AB** the release (240 000 B), **AA** the release again (the noise floor), **I12** `--initial-window-bytes 12000`, **I38**
`--initial-window-bytes 38400`; each arm its own server pair, both servers (lossy and exact) with the arm's flags.
**Forms** LOSS, DEEP18, JIT as `lab/bbr-filter/run.mjs` defines them; **cells** J1, J3, K, X; Williams order of the four arms
(`lab/order.mjs`) per form and cell; **5 rounds**: 240 visits. Fixture `dbts_b1-q8-g8` with its exact series `dbts_b1`.
Command: `ARMS=AB,AA,I12,I38 FORMS=LOSS,DEEP18,JIT CELLS=J1,J3,K,X RUNS=5 OUT=lab/bbr-filter/rows-iw-1211.jsonl`.

**Firm differences, checked before any verdict** (a run that does not show them is void): each arm's server banner
(`transport=`) names `initial_window=12000` (I12), `initial_window=38400` (I38) and no initial window (AB, AA); the window of a
visit's first acknowledgement batch (trace `windowFirst`) lies within [W0, 2 W0] for its arm wherever that batch lost nothing
(`lostFirst` 0): STARTUP only grows the window, by at most the bytes acknowledged.

**The rule.** `python3 lab/bbr-filter/verdict.py lab/bbr-filter/rows-iw-1211.jsonl --arms I12,I38`, as committed at
`b1f2ded2d`. Per arm against AB, per form and cell: the ratio of medians with a bootstrap 95 % interval for `firstShown`, the
fill, the jump (J1, J3, K), K's refill and X's exact; floor = max(30 ms over AB's median, 5 %, |AA/AB − 1|); **helps** below
1 − floor with the interval's top under 1, **costs** above 1 + floor with its bottom over 1, else **tie**; under 4 kept visits
**provisional**, one visit named, none **unreadable**, every reading printed (M1). Timings from kept visits (the relay's VOID
guard), bytes from all. **Wire**, per form, pooled over cells: each arm's blown visits (server `lost_bytes` > 1 MB) against
AB+AA, one-sided Fisher exact p < 0.05 for **fewer** and for **more**; median lost and sent bytes, the relay's overflow and the
first loss beside. **Verdict**: *the 240 000 B start costs nothing measured here* if no I-arm helps in any reading and none has
fewer blown visits on any form; *a smaller start helps* where an arm helps somewhere, costs nowhere outside the first
picture's predicted cost, and has no more blown visits; anything else said as it fell. Nothing adopted: the default is the
owner's.

**Never claimed**: a real link, a phone, a radio, the lab host; one DBT volume; the userspace relay on a 4-vCPU container
(servers and browser on CPUs 0-2, the relay on 3); 5 rounds; the `telemetry` build in every arm.
