# EXACT-PAUSES-PREDICT-REVIEW: findings

Blind review (§Reviews, `docs/queue-measure-2026-12-22.md`), 2026-12-22, of EXACT-PAUSES-PREDICT's three commits on `claude/work-ledger`:
`0a45b742e` (`docs/queue/EXACT-PAUSES-FILL/predictions.md`), `92b07b3b0` (EXACT-PAUSES-FILL's brief), `716ff3cde` (`docs/lines/client.md`).
Read against `docs/design/exact-behind-fill.md` at `050087d5b` (*D*), `docs/transport/link-ceiling.md` at `708615b98` (*LC*) and
`docs/queue/READ-AHEAD-O1.md` at `ecf047fbd`. Nothing built or run; every number below is recomputed here (**derived**) from the line cited.

## Checked and holding

* **Written before any run** (read 21:50 UTC): no `claude/exact-pauses-*` branch on origin, no EXACT-PAUSES-FILL status file, nothing
  under `docs/queue/EXACT-PAUSES-FILL/` but `predictions.md`.
* **Coverage of the press**: every §5 cell (LOSS, DEEP18, LTE, CLEAN; window and read-ahead; the host cell left out and said so) and
  arm (release as the base; P, B, P with B, P with R; P′ in read-ahead only, D:134) has a predicted press Δ and a refutation. The two
  readings of the read-ahead press (READ-AHEAD-O1.md:34: keep part not started at 1 s on LOSS and DEEP18) are both predicted.
* **Inputs traced**: F 2 148 202 B (D:74); the forms (LC:78-82; queues 200 × 1 500 B ÷ 20 Mbit/s = 0.12 s, 300 × 1 500 B ÷ 90 Mbit/s
  = 0.04 s); the release's presses (LC:148-150); the press with the fill over (LC:147, the *after* column); E = 1 533, 1 119, 64,
  ≤ 170 ms; the 294 ms standing queue (D:51); 10 MB send window (D:63); 5.1 MB (D:75-77); K1 times (READ-AHEAD-O1.md:25); keep
  frames 8-32 × 464 166 B = 3.7-14.9 MB (READ-AHEAD-O1.md:36, LC:137); BBR's 240 kB (LC:428); EXACT-LEVERS' +369/+932 ms (D:41-42);
  B's +13 to +108 ms (D:95). All match.
* **Derived numbers recomputed**: P's gain at D = 1.9 MB, 0.10/0.11/0.04/0.02 s; P with B, (F − W) ÷ rate, 0.70-0.78, 0.66-0.86,
  0.05-0.27, 0.15-0.17 s; N = 4 to 11; P with R's cost N × (RTT + q) ÷ 2, LOSS 0.13-0.88 s, DEEP18 0.15-1.87 s; the P with R
  ranges −0.65/−0.71 s to 0; LOSS bytes sent twice 0.34-2.2 MB; the unexplained rest (0.98 against 1.53 s; 0.23 against 0.572 s).
  All match but B1.
* **The brief's sentence** (`92b07b3b0`): corrected in place, first wording quoted, the commit cited; nothing else in the queue file
  changed. `716ff3cde` adds one dated clause to the client line doc. No other commit of the row.

## Blockers

* **B1. DEEP18's bytes sent twice under P with R is not what its own formula gives.** The page: "N × (RTT + q) × rate ÷ 2 …
  LOSS 0.34-2.2 MB, DEEP18 0.37-2.2 MB". DEEP18 (18 Mbit/s, RTT 46 ms, q 27-294 ms, N 4-11): 4 × 0.073 s × 1.125 MB/s = 0.33 MB;
  11 × 0.340 s × 1.125 MB/s = 4.2 MB (derived; under D's 5.1 MB, so the "never above D" cap does not bind). The page's 0.37 is the
  lower end at LOSS's rate, and its 2.2 MB is LOSS's upper end copied. It is also inconsistent with the page's own time cost for
  the same arm (1.87 s × 2.25 MB/s = 4.2 MB). The refutation ("above D, or zero") is unaffected, but a pre-registered number the
  run is read against does not follow from its source: corrected in place to 0.33-4.2 MB (plus at most one frame in progress)
  before the run.
* **B2. P with B has no refill prediction.** "The other readings" gives the refill end for P and P′, B, and P with R; P with B,
  one of §5's arms (D:134), has none, so the brief's "every cell and arm of §5 has a prediction and a refutation" does not hold for
  that reading (§5 reports it, D:142-143). One row with its label, source and refutation.

## Minor (no blocker)

* **m1. E's bound cited to the wrong quantity.** "never more than E (D:113-114, the bound)": D:113 bounds P's gain by "the 1.3-1.7 s
  excess" over the link floor (2 624 − 931, 2 318 − 1 001 ms), while the page's E is the press minus the press with the fill over
  (LC:147), a tighter, derived bound. Say E is the page's own derived bound, tighter than D's.
* **m2. W's cap is applied two ways.** LOSS's upper W, 400 kB, is the queue (300 kB) plus one BDP (100 kB); CLEAN's, 450 kB, is the
  queue alone; DEEP18's and LTE's are the 294 ms queue alone. The header promises "the arithmetic shown"; W's is not. One rule,
  shown: by it LOSS's P with B gain moves by at most 0.04 s (derived), inside the prediction's band and its refutation.
* **m3. "D ≥ 1.9 MB"**: D:72-75 says "about 1.9 MB", derived there; the page writes it as a lower bound. The P tie does not rest on
  it (the page computes the 1.9 MB case), so only the wording.

## Verdict

Not ready: B1 and B2 are fixed in place on `claude/work-ledger` before EXACT-PAUSES-FILL runs. EXACT-PAUSES-PREDICT-FIX and its
review are appended; EXACT-PAUSES-FILL now needs EXACT-PAUSES-PREDICT-FIX-REVIEW done and cites the fix's commit. Nothing to merge
(ledger only).
