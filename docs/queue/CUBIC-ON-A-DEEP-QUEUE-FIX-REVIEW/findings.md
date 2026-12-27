# CUBIC-ON-A-DEEP-QUEUE-FIX-REVIEW: findings

Reviewed 2026-12-27 by a session that wrote none of the work: PR 1019, `claude/cubic-on-a-deep-queue` at `a5ae4a590`
(the fix, from `60fde01df`), against `docs/queue/CUBIC-ON-A-DEEP-QUEUE-REVIEW/findings.md`. Theory page; nothing was
built or run, here only round models. **Verdict: ready to merge: `claude/cubic-on-a-deep-queue`, `a5ae4a590`** (not
merged by this row). W1 is a scope finding carried into CUBIC-QUEUE-CAP-PROTOCOL, not a fix row; m6–m8 are minors.

## Checked and holding

* **Nothing else changed.** `60fde01df..a5ae4a590` touches the page, its model (`.py`, `.out`) and design.md's one §Open
  line only (read).
* **B1 closed.** The let-go is no longer a smoothed-RTT test; the page states why none can be (Little's law, as the
  findings put it) and replaces it with a drain round (BBR's ProbeRTT form). Its steady state against its threshold,
  recomputed (derived): the read round holds *r̂ · m* in flight, so its round trip is *max(b + noise, m · r̂/r)*; it
  passes while *r̂/r < 1.25* and the round's least delay noise is under *0.25 · m*. The alarm at 3 × least sits above
  the cap's own *2 · m · r̂/r* = 2.0–2.2 m for r̂/r ≤ 1.1. Holds as the page writes it.
* **Model rerun.** `python3 -I docs/transport/cubic-on-a-deep-queue.py` reproduces `.out` byte for byte (2026-12-27).
* **An independent model** (`probe_check.py`, `.out` here; theory: least and the rate filter learnt from samples, start
  from slow start, smoothed RTT as an EWMA, 5 seeds, delay noise per packet): no let-go on the reader's own queue on
  any of §1's four links over 30 s at rate noise ±0–10 % and jitter 0–8 ms; own queue 23–27, 47–53, 7–11, 17–21 ms
  against the page's 23–28, 47–54, 7–11, 17–21; fill 0.991–0.999 of the link (the page: 0.996–1.000; this one counts
  the start), both under K1's ×1.02 tie (measured). The page's 914 → 215 and 1 710 → 1 037 ms over a whole fill hold.
* **M1 closed** (read, quinn-proto 0.11.19 from crates.io): the app-limited return at `congestion/cubic.rs:102` does
  not touch `recovery_start_time`; `t = now - ca_start_time` at :131; the window grows one MTU per acked packet at
  :160–161 when `w_cubic` is far above it. The page says so and why the trait cannot reset `t` cheaply. Holds.
* m1 (≈ 231 ms) recomputed and corrected; m2 (the buffer as time, its scope) stated; m3 (`migrate` IPv4 same-IP at
  `connection/mod.rs:3069`; the pacer's 1.25 at `connection/pacing.rs:92`) read and stated; m4 stated as not rechecked;
  m5 per-link cells for §2–§4 added. All hold.
* Predictions 1 and 3 reworded as the brief asks (1 read by the drain round's log; 3 "back to the link within 2.5 s").
* Merged onto `claude/release-gather-13` in a scratch tree (`5c2d687fe`): every line doc within 12 288 bytes
  (`transport.md` 12 285). Comment budget ok. `scripts/gate.sh --quick --no-browser` stops at its prerequisites (no
  WASM build here, none installed by rule): CI did not run; the change is docs only.

## W1 (scope, carried to the protocol): delay noise held over a round fails the read on short base round trips

Both models draw the delay noise per packet, so a round's least sample falls near the base. If the noise is held
for a round or longer (a radio's or a Wi-Fi contention's state that outlasts 10–26 ms; not known from a source here,
as the page says), the read fails whenever that round's offset exceeds *0.25 · m*: 2.5 ms on Wi-Fi's 10 ms, 5 ms wired,
6.5 ms at the cellular median, 13 ms at the slow tail (derived). `probe_check.py` with the noise held a round: the
cellular and wired cells still never let go; **Wi-Fi with 0–5 ms or 0–8 ms lets go at 2–16 s in every seed** (model),
then today's Cubic. The fallback is today's, so nothing is worse than today, but the page's Wi-Fi cell ("327 · 97 ·
87 ms if the queue is ours") and "the read round's 1.25 margin takes the rest (model to 8 ms of jitter)" hold only for
per-packet noise. Prediction 5 (Wi-Fi within the noise of `cubic-restart`) would not see the saving lost. The protocol
row should log the drain rounds on its Wi-Fi arm too, and the page's noise line name the per-packet assumption. Not a
fix row: the question is cellular, where the rule holds under both noise forms.

## Minors (for the row that gathers minors)

* m6: W1's wording on the page: "model to 8 ms of jitter" → "to 8 ms of jitter drawn per packet; noise held a round
  over a quarter of the base fails the read".
* m7: §6 says the server "goes back to behaving exactly as today"; §1's M1 paragraph says it is today's quinn, not the
  RFC's Cubic, and regrows about a doubling a round. "exactly" overstates it.
* m8: the fix did not touch `docs/lines/transport.md` (the procedure's step 7); it still describes the first version.

## For the owner, in plain words

The fix does what the review asked. The safety check no longer looks at the delay alone, which the limit itself
fooled; every two seconds it briefly sends only what the line carries and sees whether the delay drops. Two separate
simple models, the author's and mine, agree that on a phone's own mobile line it never switches itself off, keeps the
0.9 s → 0.2 s saving for the whole load and costs the load under one percent. One case is weaker than the page says:
on home Wi-Fi, if the delay wobbles by a few milliseconds and the wobble lasts longer than a round trip, the check can
misread it and switch the limit off within seconds — back to today's behaviour, never worse. The lab trial's design
should watch for that. Ready to merge into the gather branch; the lab trial is next.
