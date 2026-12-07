state: done
started: 2026-12-07 17:21 UTC
heartbeat: 2026-12-07 17:40 UTC
by: gMGb9YPo
outputs: findings here; the re-run's rows and test output in docs/queue/DBT-HW-G8-REVIEW/rerun/, the planted mutant's in mutant-noreset/. Nothing changed on claude/hardware-table.
## Resume
Done 2026-12-07 17:40 UTC. Nothing to resume. No blocker: PHONE-CARD-COMPLETE may pin claude/hardware-table at bff4f67a0 for DBT at G 8. F1 to F3 are for the branch's next writer (not a fix row: the brief allows fixes only for a blocker).
## Result
Read blind at `claude/hardware-table` bff4f67a0 (commits 8b882e4a6, fc304326b, 969b00a92, 0eca05195, bff4f67a0), against `client/decode/av1-webcodecs.js` at the same tip.

1. **Units decoded back (M)**: rebuilt from scratch (`ingest/tools.sh` aomenc 3.15.1, dav1d 1.5.4; `fetch_data.sh dbts_b1`, checksums pinned) with `make_dbt_units.py --slices 12`: the four sets byte for byte the sizes §23.4 gives (5 636 600, 2 656 487, 5 518 965, 2 600 633 B); the script's own checks passed (dav1d chroma all 512, a sequence header on each group's key unit and no other).
2. **The group's cost as the product pays it**: holds for a jump. `av1-webcodecs.js` sends a group's units one in flight, the next once the frame before it is out; `latency()` does the same, and `output` sums `own` from the key through the slice. The theory's 2 ms differences (the product's `setTimeout(0)` a unit) are negligible.
3. **Dry run re-run (M)**: `node lab/devices/hwdbt.test.mjs --rounds 2`, one cloud container (4 cores, Xeon 2.3 GHz, headless Chromium, SwiftShader, software only): **24 of 24 pass**. Software `output` medians: full G 8 309.1 against G 1 74.1 ms (4.17 x), crop 133.2 against 31.8 ms (4.19 x); the author's run had 400.9/98.2 and 176.4/40.8 (4.08 x, 4.32 x). Absolute times differ by container; the ratio, the registered quantity, sits in 3-6 x on both runs. Luma equal to dav1d's 192 of 192; hardware refused (OperationError), recorded.
4. **Mutants**: `nochain` killed, `fixed` moves G 8 latency 25.1 and 21.9 ms a unit (20 put), `grey` 1.00. **My own planted mutant** `noreset` (the chain never reset at a group's key): 3 claims fail (the chain check, `nochain`'s control, G 1's `fixed`); killed. Rows in `mutant-noreset/`.
5. **Rows re-derived** from `docs/decode/hardware-dbt/g8-2026-12-07/hwdbt-as-written.jsonl`: the `output` medians and G 1 `own` exact; per-round ratios 4.18, 3.93 (full) and 4.15, 4.38 (crop), all in band.

**Findings, none a blocker:**
* **F1 (should fix, scope).** `output` at G 8 is the cost of entering a group anywhere but at the frame after the one decoded last: a jump or a step backward. A forward scroll, the product's main movement (queue-2026-11-30 Amendments 1, 11, 12: jumps out of scope), pays one unit, `own`, which the rows already hold. §23.4 says "a latency claim at G 8 is a jump's" but not this. The phone's G 1 against G 8 reading should quote `own` for a forward scroll and `output` for a step back, not `output` alone.
* **F2 (minor, the table).** §23.4's dry-run table does not re-derive exactly from its pushed rows: `own` key full 96.5 (table 98.2), crop 40.8 (42.0); crop medians by position 41, 96, 139, 185, 241, 288, 338, 382 (table 42, 96, 140, 186, 245, 294, 343, 389); full within 4 ms. So crop delta/key is 1.13, not "1.07-1.10". Still inside the registered 0.6-1.3; no verdict moves.
* **F3 (minor, the tool).** The registered refutation ("the median ratio over rounds", and "the per-position rows say how") is not computed by `hwdbt.js`'s summary: it was worked out by hand. Print both in the summary before the phone run so the verdict is read, not computed.
* **n1.** "a lower bound, by the read of one frame at most (D)": the product reads frame k back while unit k+1 decodes, and flushes at a group's end and before a key; the lab does neither. The contention is not bounded, so "about", labelled theory. **n2.** The `fixed` claims accept 10-30 ms for 20 put: a kill, not a measure.

**Fixtures and limits.** One DBT volume (`dbts_b1`, system B), 12 of 50 slices (positions 0-7, 0-3), Q 8, G 1 and G 8; one cloud container's CPU, software decode and SwiftShader GL; 2 rounds (the mutant 1). Nothing here is a phone's or a hardware decoder's number.

**For the owner, in plain words.** The tool that will time the phone's hardware decoder on DBT slices coded in groups of 8 counts what it says it counts: to show a slice inside a group it adds up the decoding of every slice from the group's first one, as our viewer's decoder has to do. I rebuilt its test files from scratch, re-ran it, and broke it on purpose in a new way; it caught the break. One caution for reading the phone numbers later: that "group" cost is what a jump or a step back costs. Scrolling forward, which is how the viewer is used, costs one slice's decode, and the tool records that too. Nothing here needs your decision.
