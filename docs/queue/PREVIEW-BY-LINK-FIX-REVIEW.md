state: done
started: 2026-12-06 17:36 UTC
heartbeat: 2026-12-06 17:38 UTC
by: jZYYswrP
outputs: findings here; docs/lines/client.md on claude/preview-vs-preview 767683f54; nothing built, no PR, nothing merged
## Resume
Done 2026-12-06 17:38 UTC. Nothing to resume. No blocker, so no fix row; the four notes below are for whoever next touches §13.
## Findings
Read: `git diff dd700ef1c 83c7fbe66` on claude/preview-vs-preview (§13 of docs/client/evidence/preview-vs-preview.md,
lab/resolution-preview/ceiling.py, preview-run/ceiling.txt, docs/lines/client.md). Nothing outside §13, the script, its output
and the line doc changed.

**Closed as asked.**
* **B1** closed. §13.6 is amended before any run, dated; `navigator.connection` is description only; branch (3) decides on the
  metadata fetch's time only; cellular and `rtt` wait for a public-address host; the prediction re-stated. Sources fetched here
  and matching their pins: the WICG draft (https://wicg.github.io/netinfo/, sha256 `0e287090317b`), `rtt`: "excluding
  connections made to private address space [[!RFC1918]]"; Chromium main `net/nqe/network_quality_estimator_util.h` (sha256
  `32befffb5b9e`): "This includes localhost, hosts on private subnets, and hosts on subnets that are reserved for specific
  usage"; its `.cc` (sha256 `19e97721eac3`), line 46: `if (!ip_address.IsPubliclyRoutable()) {`.
* **M1** closed: both bases stated. Re-derived from `preview-run/rows.jsonl` with code written here (not ceiling.py):
  `dbts_b1` CLEAN viewable V' 1 363 / 1 171 ms, gain 344 / 152 (ratio / pixel); with 2 x 103.6 = 207.2 for 207.1, 153.
  LTE R / V' medians 1.36 / 1.51, LOSS 2.19 / 2.60, gain 0. ceiling.py prints ceiling.txt byte for byte; the old script
  at dd700ef1c prints the old ceiling.txt byte for byte (the old columns unchanged). 207.1 and 52.6 trace to
  link-profiles.md §5 on claude/link-profiles-map (2 x 103.6, 2 x 26.3, K2; its line "52.6 ÷ 207.1"). *G*_R 81 / ~98
  (45 ÷ 0.555; 45 x 103.6 ÷ 47.7) check.
* **N1** closed ("185, 174 (*viewable* a tie)"). **N2** closed: the phone's 48 ms is at link-profiles.md §5 as quoted
  (2.41 s ÷ 50, round 2, 32 loads; 75 ms on 11-22); reading it as an upper bound, so 97 Mbit/s as a lower bound, follows
  (wire inside the fill); 97 ÷ 0.555 = 175. **N3** closed: scoped to Chromium, Safari 26.4 noted as untested.

**Notes (no blocker; for the next edit of §13).**
* **N1 · one quote attributed to both attributes is `downlink`'s only.** §13.3 reads "and of both: \"In absence of recent
  bandwidth measurement data, …\"". The draft's `rtt` reads "In absence of recent RTT measurement data, the attribute value
  is determined by the properties of the underlying connection technology." Quote each, or say "of each, in its own words".
* **N2 · a stale range in §13.3** (line 811): "A 10 Mbit/s ceiling cannot place a crossover at 45–81 Mbit/s" predates the
  pixel basis and the phone figure; now 45–98 on this host and ≥ 97 (~175 at the faster pack) on the phone. The argument
  only strengthens.
* **N3 · `dbts_c1`'s view decode is measured, not only interpolable.** ceiling.py's VIEW_DECODE takes it by pixels from
  `dbts_a1` (63.3 ms), while §10 R1 quotes K2's measured 57.4 ms on one decoder (delivery-comparison.md §A3); its pixel
  factor would be 0.298, not 0.364 (*derived*). No result moves: that cell's other arm is E and its gain is 0 on both.
* **N4** · a double blank line after §13.6's amendment paragraph.

Not done: no mutant (no test added; the script is arithmetic, checked by an independent re-derivation instead).
## Result
1. PREVIEW-BY-LINK-FIX closes B1, M1 and N1-N3 as the review asked; nothing else changed. No blocker.
2. Re-derived independently from preview-run/rows.jsonl: the one surviving gain at the faster pack is 152 ms (pixel) to
   344 ms (ratio) on dbts_b1 CLEAN viewable; every other phone cell 0 (*derived* from *measured* rows).
3. The new quotes match their sources at the stated pins, except one sentence quoted for both `rtt` and `downlink` that
   is `downlink`'s wording (N1). Notes N2-N4: a stale 45-81 Mbit/s range, dbts_c1's measured decode unused (moves nothing),
   a blank line.
4. Verdict stands (theory, this scope): no link rule; the AV1 view stays the first picture on phones; the phone cell is
   now runnable as pre-registered once built.
5. Fixtures and limits: PREVIEW-RUN's three DBT volumes of one dataset (dbts_b1 about 2x a phone, the only one where the
   level applies) and one lossy-sourced clip; one 4-core cloud container, SwiftShader, headless Chromium 158, a userspace
   relay; the faster pack derived from a G 1 host measurement; the phone's d_V from one phone, one round, before the
   faster pack; no phone run.

For the owner, in plain words. The fix did what the review asked. The phone test no longer relies on the browser's own
speed guess, which by design ignores servers on your home network; it now decides only on how long the page's own first
small request takes, and the browser's guess waits for a server with a public address. I redid the arithmetic from the raw
measurements with my own code: after last week's faster decode, the half-size exact picture beats the AV1 view by 0.15 to
0.34 s on one large volume on a fast link, and loses everywhere else. So the answer is unchanged: keep the AV1 view as the
first picture on phones, with no link-based switch. Four small text slips remain for the next edit, none changing a number
that matters.
