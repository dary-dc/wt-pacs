# ORDERED-LIST-TRIAL-REVIEW: findings

Blind review (this session wrote none of the trial) of `docs/transport/evidence/list-against-today.md` and its rows on
`claude/ordered-list-trial` at `b867763911` (PR 1109), against the trial's brief and its two amendments of 2026-12-30,
`queue-measure-2026-12-22.md` §Reviews and §Rules of this file. 2026-12-31.

## What was checked, and what held

* **Pushed before the first counted row (read, GitHub's branch activity):** the protocol `11bfb806fa` pushed
  2026-12-30 23:45:36 UTC; the post-pilot amendment `598aff2a70` pushed 2026-12-31 02:51:00; the first counted visit is
  stamped 02:51:06 (`t` of round 0's first row). Held, by six seconds.
* **The rows are what the page says (read):** 1 386 rows, rounds 0–10, 126 a round; 396 visits each of T, TS, D and 99
  each of T-cubic, D-cubic (c725 only); every row's flags, tree and query as §1's table; no row with an error, no step
  never shown (no 15 s cap used). Arms interleaved: within each round, link and cell the order rotates (r40, r150, f20:
  all six orders of three; c725: ten orders of five). The design's commit `2b7c5af0da` is the one
  ORDERED-LIST-LIMITS-BUILD-REVIEW passed for the trial. The pilot (rounds 100–101, 252 rows) is apart; its reader
  output asks 39 rounds, as §2 says.
* **The numbers recompute (measured, by this review's own script, not the trial's reader):** `recompute.py` here, output
  `recompute.txt`. Every median, paired median and 95 % interval in §4's table, the SMALL paragraph, the Cubic paragraph
  and the TS paragraph matches. `against_today.py` rerun on the rows reproduces `against-today.txt` byte for byte.
  Bytes for each byte needed and frames twice match the reader's lines; the TURN-CLOCK frames "handed twice" at c725
  and f20 are not sent twice over the link (bytes of the frames landed once, for each server→client datagram of the
  relay: 1 424 B under TURN-CLOCK, 1 320–1 424 B in every other cell; **derived**).
* **No D loss anywhere (measured):** no judged step on any link has D − T's interval wholly over 0. The verdict's core
  (D faster than T where T waits seconds, slower nowhere) holds on the rows.
* **Sensitivity, VOID visits put back (derived; not a claim, since the protocol leaves them out):**
  `recompute-with-void.txt`. No verdict of D − T or TS − T moves on any link. The VOID visits' relay lateness is p99
  1.1–1.6 ms (median by arm), against effects of 170–2 900 ms.

## B1 · The owner's controller test is not done on FLICK, and what is done rests on a saturated arm

The second amendment (the owner, 2026-12-30): *"On c725, today and the design run also under `cubic-restart`, flick and
jumps: a gain that is there under one controller only is reported as a failure of the design."* FLICK under Cubic has
no T-cubic figure (VOID in 11 of 11 rounds), nor OPEN-SCROLL. JUMPS and BURST under Cubic rest on 7 pairs out of 11,
from an arm VOID in 52 of 99 visits (53 %), past the page's own amended limit of one in four had it been read by arm.
The verdict (§5) and the Result say "where measured" but mark nothing **provisional**, while the one gesture the owner
named beside JUMPS is not measured. With the VOID visits put back (sensitivity only), FLICK gives D-cubic − T-cubic
−346 ms [−353, −344] over 11 pairs, so the rerun is expected to hold; that expectation is not a measurement.
*Fix:* rerun at c725, T-cubic and D-cubic only, FLICK, OPEN-SCROLL and SMALL, interleaved and seeded, until each cell
has at least 6 non-VOID pairs, by the protocol as written, the rig unchanged, on the trial's rig in one cloud container.
Simplest first: nothing else running in the container while the relay works (no build, no other visit). If T-cubic is
still VOID in more than one in four of these visits, end it there and say the relay cannot carry Cubic's queue at c725,
naming its lateness, and mark the controller check **not measured** on FLICK in §5 and the Result, the verdict
provisional on it. A new VOID rule is not written after seeing these rows. The results go in a dated section of the page.

## Minors (to the fix row; none alone would need a round)

* **m1 · The first saturation rule.** §2 wrote one VOID visit in ten as where the host saturates. The pilot read c725 at
  13 of 90, and the rule was loosened to one in four 85 s after the pilot's last visit, before any counted row. Under
  the first rule c725 (103 of 495, 21 %) and f20 (32 of 297, 10.8 %) are both past saturation. The amendment was pushed
  in time, and it is stated, but §4 should say plainly that under the rule as first registered nothing at c725 or f20
  would be claimed. It should also give the sensitivity above (no verdict moves with the VOID visits back; their
  lateness is about 1 ms against effects of hundreds), so that a reader can weigh the change.
* **m2 · SMALL at c725 and f20 is on 2 and 4 pairs, not "5–6 rounds".** D − T and D-cubic − T-cubic at c725 pair 2
  rounds; TS − T at c725 and all of f20 pair 4. That is below §2's minimum of 6, and c725 SMALL is VOID in 5 or 6 of 11
  rounds in every arm. §4 calls each "a gain", and §5 and the Result's "0.8–12.4 s sooner" take their lower end from
  f20 (−824, 4 pairs). Say the pairs, and mark those cells short of their `n`. The B1 rerun covers c725 SMALL; f20 SMALL
  needs 2 more counted pairs at least, run beside it.
* **m3 · "Today as deployed."** At `8f4e57e668` the server's default controller is `bbr` (`server/src/transport/tuning.rs`
  `#[default] Bbr`; `docs/defaults.md`: 240 000 *"under `bbr`, the default"*), and `bbr-bound` is opt-in. T runs the
  brief's flags, which is right for the trial. The page should name T as the release with the brief's flags, not as the
  release's defaults. No release on its defaults was run.
* **m4 · The amendment's time.** §2 dates the amendment 02:55 UTC. It was pushed at 02:51:00, and the first counted
  visit is 02:51:06. Write the push time, so that "before any counted row" can be checked from the page.
* **m5 · Prediction 2's scope.** The model gave JUMPS and BURST as means of their steps. The verdict "held, 2.5–2.9 s on
  each step the model named" uses the late steps. Read step by step, the first steps fall short of a frame's 0.86 s: r150
  JUMPS's 1st is −167 [−327, +21] (the same), r150 BURST's 3rd is −244, and r40 JUMPS's 1st and BURST's 3rd are the
  same. Say so: held on the means and on every step after the first two.

## Verdict

Not "holds" yet: B1 and m1–m5 go to `ORDERED-LIST-TRIAL-FIX` on `claude/ordered-list-trial`, PR 1109 updated, the
ledger page copied again; `ORDERED-LIST-TRIAL-FIX-REVIEW` after it. The rows support the design's gain and the absence
of any loss on the four links. What is owed is the owner's Cubic check on FLICK, and honest scope on the cells the host
could not carry.
