# BBR-HELD-STARTUP-FIX-REVIEW: findings

Blind review, 2026-12-31, by a session that wrote neither LIST-LIMIT-AND-CONTROLLER nor the fix. Reviewed:
`claude/bbr-held-startup` at `45f830f3bc` (draft PR #1107 into `claude/release-v0`), the fix's rows at `f08ffd5bb7`.
Verdict: **the patch holds; the test does not hold to its claim** (B1), so one fix row and its review.

## 1 · The patch, read (holds)

* Against quinn-proto 0.11.19 from crates.io (sha256 `0e750cca…befbe`, the checksum `patch_crate.sh` pins):
  `calculate_cwnd`'s Startup branch, `else if (self.cwnd_gain < target_window as f32) || (self.acked_bytes < self.init_cwnd)`
  then `self.cwnd += bytes_acked`; the patch puts `!app_limited &&` before the whole guard and passes `on_end_acks`'s flag in.
  ProbeBw's branch (`is_at_full_bandwidth`), ProbeRtt's early return, the pacing rate and the recovery window are untouched.
* RFC 9002 §7.8, quoted (rfc-editor.org, fetched 2026-12-31): "When bytes in flight is smaller than the congestion window
  and sending is not pacing limited, the congestion window is underutilized. [...] When this occurs, the congestion window
  SHOULD NOT be increased in either slow start or congestion avoidance." The flag the patch reads is
  `app_limited = buf.is_empty() && !congestion_blocked` (`connection/mod.rs:947`), and a pacing delay sets
  `congestion_blocked` (`connection/mod.rs:627–635`), so a pacing-limited sender is not counted application-limited, as the RFC asks.
* Simpler form: none found; the brief's option (2), a wrapper, is not needed since the patch's test runs in the gate.

## 2 · The test, rerun and mutated (B1)

Rows: `mutants.txt` (one cloud container, debug build, loopback; times are not a reader's).
* As pushed: 3 of 3 pass, window exactly 4 194 304 B (the initial window) after ~19 MB sent.
* Mutant *gate inverted* (`app_limited &&`): killed 2 of 2 (window 23.7–23.8 MB).
* **B1 — mutant *gate on the first disjunct only*** (`(!app_limited && cwnd_gain < target) || acked_bytes < init_cwnd`,
  a plausible misplaced parenthesis): **survives 3 of 3**, window 8 358 563–8 358 728 B, under the assertion's
  `2 * initial` = 8 388 608 B by 30 kB. The doc comment claims "the window is still the initial one"; the assertion lets
  the window grow by one initial window. Fix: `assert_eq!(cwnd, initial, …)` (17 of 17 runs of the fix, its 14 and these 3,
  gave exactly the initial window), and this mutant shown killed.

## 3 · The model, recomputed with the mode trace (the re-pointed check)

`ab.sh` here: `wsim.rs` and `bbr-modes.patch` of LIST-LIMIT-AND-CONTROLLER, `WSIM_MODES=1`, arms u (as published) and
p (the fix's patch, byte-identical to the branch's), seeded order u p u p, all three tests. Rows: `rows.tsv`, 624 an arm
(416 rows + 208 mode rows). Fixtures and limits as LIST-LIMIT-AND-CONTROLLER/page.md §0 (a model; no time is a reader's).
* Spread 0: both runs of each arm identical. The fix's "2 of 416 rows move" reproduces; **plus one mode row**.
* m1: the fix's evidence §3 says both moved rows are "the second session"; one is the first (`s0`, under-way 1 162 → 1 161 kB).
* **The re-pointed case, slow-deep-two, W 2 MiB, session s1** (the only BBR run of the 80 traced that W first holds in Startup,
  both arms): W first holds at 4.49 s in Startup; **in both arms BBR is still in Startup at 10 s**, bandwidth estimate
  5.1 Mbit/s, gain × BDP 84 kB. The window: u 5 431 kB still growing, p 3 307 kB flat (peak = end). Queue 2 205 → 2 204 ms,
  loss 0.0168 and use 0.843 unchanged. Without W, or at W 4 MiB, the same session leaves Startup at 5.44 s.
  So the patch does what it says — no growth while held — and **does not end held Startup**: the sender stays at
  Startup's gain while W holds, and its window stays at ~1.6 × W (theory: growth until W binds, plus what is acknowledged
  in the round it binds). Nothing the network sees changes in the model.
* m2: the evidence §3/§4 and the Decided line say what the patch stops but not that BBR stays in Startup while held; one clause
  each, with this trace.

## 4 · Elsewhere

CI on `45f830f3bc`: gate (lab), gate (native), parts, deploy green; gate (product) running at review time. Nothing outside
the brief changed (the line doc's trims are its size rule's).

## For the owner, in plain words

The fix is correct: when the list's own limit holds the sender back, BBR's window no longer grows, as the QUIC standard
asks. But its test would also pass a subtly wrong version of the fix, so the test is tightened to say exactly what it
claims. And on the one modelled link where this case happens, BBR still stays in its start-up phase while held; the fix
only stops the window growing, and nothing the network sees changes. The write-up should say both.
