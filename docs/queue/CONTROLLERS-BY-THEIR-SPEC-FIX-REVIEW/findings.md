# CONTROLLERS-BY-THEIR-SPEC-FIX-REVIEW: findings

*Blind review (session Zp25WSym; the page GiTzUupC, its review LqnorPL1, the fix 7wzGmyPY), 2026-12-26, of
`claude/controllers-by-spec` at `c83313226` (draft PR 941 into `claude/release-v0`) against
`docs/queue/CONTROLLERS-BY-THEIR-SPEC-REVIEW/findings.md` and the fix's brief. Not merged. Theory only: nothing was timed.
(S) is a source's own text; (D, review) is derived here, with the script named beside it.*

## What was checked, and how

* **Sources** fetched again 2026-12-26: draft-ietf-ccwg-bbr-07 (`addbcf4b687b`), RFC 9406 (`43e3ddc1d344`), RFC 9438
  (`baa4dd77295e`): the page's prefixes. Every quotation this fix adds was matched against the whitespace-normalised text:
  RFC 9406 §4.2–§4.3 (`cwnd = cwnd + (min(N, L * SMSS) / CSS_GROWTH_DIVISOR)`, "If CSS_ROUNDS rounds are complete, …"),
  RFC 9438 §4.10 (the K = 0 sentence, which §4.8 also has for a timeout) and §5 ("With a deterministic loss model …"),
  draft-07 §2.6, §5.5.9, §5.5.10.2. **All verbatim, in the sections named.**
* **B1 closed.** `CAP = min(15 MiB, 10 MB)` as `docs/native/quic_streams.py:43`; the server keeps quinn's default
  (`TransportTuning::default()`, `server/src/transport/tuning.rs:86`; the review's `main.rs:119` is a test). Recomputed by hand:
  cellular median BDP 334 750 B + 725 ms × 12.875 MB/s = 9.67 MB < 10 MB, so the buffer binds; queue 500–725 ms CUBIC,
  350–725 NewReno; the jump 163 + 26 + 725 = 914 ms, 250 kB 770; p10 1 710 · 888; Wi-Fi 327 · 259. No stale 463, 652, 508,
  221, 308 is left outside the dated corrections.
* **B2 closed**, and the fix's step past the review holds: CSS ×1.25⁵ = 3.05 from BDP + 4 ms (386 kB) gives 1.18 MB, 66 ms;
  the doubling bracket 157 ms; p10 127–305 ms. With K = 0 and C = 0.4 segments/s³, 8.49 MB more takes (5 847 / 0.4)^⅓ = 24.4 s,
  from 2.36 MB 23.3 s; in a 2.7 s fill W_cubic adds 0.4 × 2.7³ ≈ 8 segments and the Reno-friendly α ≈ 0.53 a round about as
  many, so the fill stands CSS's queue (D, review). The jump during it 189 + 66–157 = 255–346 ms.
* **B3: the per-ACK check and the `max` are closed; the rate claim built on them is not (B1 below).** The 33–41 % reproduces
  (seeded, the review's `slide.py`).
* **m1–m8** handled as worded (m2's v3 window-bound row, m3's two quotes, m4's N_RTT_SAMPLE, m5, m6, m7's header, m8 in
  §The answer). m1: the fix's 33 mutants fail; of 22 of this review's own (`mutants.txt`), 15 fail and 7 survive: four are
  equivalent on every printed value (`<=` at a boundary no input reaches, the seed), three move the sliding window's edges
  (minor m1 below).
* **Nothing else changed:** three files, every hunk maps to a finding. On the tree merged onto `claude/release-v0` at
  `2c2fc1849` (no conflict): `check_links.py` 3 unresolved, all outside this PR; comment budget ok; `docs/lines/transport.md`
  12 273 B ≤ 12 288. CI on `c83313226`: gate-passed, gate lab/native/product, parts, deploy all success. The local gate was not run.

## Blocker

**B1. "At most 5–6 % of the rate given up at 1 % random loss (an upper bound)" is not an upper bound.** The fix derives it as
P(cut) × Headroom: a cut probe's "whole cycle taken at the headroom", 0.85–1.06 BDP in flight "until the next probe". The draft
keeps the cut past the next probe. `StartProbeBW_REFILL()` resets only the short-term model (S, draft-07 §5.3.3.9 pseudocode,
`ResetShortTermModel()`); `inflight_longterm` then rises only in UP, by `RaiseInflightLongtermSlope()`'s `growth_this_round = 1 <<
BBR.bw_probe_up_rounds` (S, §5.3.3.9), i.e. 1, 2, 4, … packets a round while it binds, each of those rounds itself tested; and after a cut
the next UP is precautionary: "the following ProbeBW_UP phase is a brief "precautionary bandwidth probing" phase that lasts only
until C.inflight reaches BBR.inflight_longterm" (S, §5.3.3.6). At the cellular median a bound of one BDP (230 packets) needs about
six such rounds to pass 1.18 BDP, with a 22–28 % chance of a cut in each (the page's own one-round figure), so most cycles after a
cut cruise below the BDP again (theory). A cut on a packet sent in REFILL also takes its `tx_in_flight` from CRUISE's 0.85 of the
bound, so the bound can step down to its floor, 0.7 of the target, CRUISE at 0.6 BDP (theory). A packet-level model of the
draft's ProbeBW (`v3rounds.py`; one flow, a fixed link, iid loss, 2 000 cycles, seeded; it leaves out the short-term bound's cut
in a lossy CRUISE round, §5.5.10.3, which pushes the same way) gives, at 1 % (D, review, `v3rounds.txt`):

| link | P(cut) × 15 % (page) | REFILL-sent losses tested too (§5.5.10.2's prose) | only UP-sent losses tested |
| --- | ---: | ---: | ---: |
| cellular p50 | 5.4 % | 19.9 % | 7.1 % |
| cellular p10 | 5.0 % | 20.4 % | 8.4 % |
| Wi-Fi p50 | 6.1 % | 25.3 % | 8.3 % |

Both readings exceed the stated bound; at 0.5 % both stay under 5 %. The model's limits are its own (no ACK aggregation, no
ProbeRTT, a step-wise UP), so its numbers are a scale, not a result; but the bound fails on its own terms. The claim stands in
§BBRv3 *Settles at*, §The owner's assumption *Lossy*, §Where theory cannot order (v1 against v3), the plain prose ("at most about
5 % of the speed"; "A random loss barely matters to them"), and `controllers.py`'s last column. The directions hold, and v1's
lead over v3 under 1–3 % random loss is wider. *Fix:* drop the bound or derive it with the bound's persistence and the
precautionary probe (a model, labelled (D) with its limits, is fine); say which reading of the test it takes; restate the five
places and the column; the plain prose says what 1 % costs v3 in a range, not "at most 5 %".

## Minors

* **m1.** `check()`'s docstring "each term's mutation fails one" still overclaims: `sum(lost[:n - 1])`, `range(n + 1, …)` and
  `(n + 1) * BBR3_LOSS_THRESH` in `inflight_too_high` survive (`mutants.txt`); they move the printed shares by ≤ 0.003. Narrow
  the docstring or pin the window's first check.
* **m2.** The draft's pseudocode tests on each *lost* packet (`HandleLostPacket`), armed by `check_probe_loss` when UP starts
  ("After one round of REFILL, start UP", §5.3.3.9); a REFILL packet counts when its loss is detected after that. The page's
  "on that ACK's rate sample … over REFILL and UP" is the prose's reading; say which the simulation takes (it matters to B1).

## Verdict

Not ready to merge: B1 open. B1–B3 and m1–m8 of the review are closed as asked, save the rate claim the B3 fix added.
CONTROLLERS-BY-THEIR-SPEC-FIX-2 and its review are appended.
