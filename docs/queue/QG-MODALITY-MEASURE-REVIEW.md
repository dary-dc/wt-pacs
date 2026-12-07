state: done
started: 2026-12-07 15:37 UTC
heartbeat: 2026-12-07 15:40 UTC
by: Sc7ZnPka
outputs: this file; docs/lines/codecs.md (Open 9, one review line) on claude/work-ledger; nothing built, no branch, no PR (the brief names none)
## Resume
Done 2026-12-07 15:40 UTC. Reviewed claude/qg-modality 8c6821be6 blind, from the pushed rows (lab/av1/qg-modality/rows/). No blocker, so no fix row. Nothing left to resume.
## Result

Labels: (R) re-derived here from the raw rows, (D) derived, (T) theory. Fixtures and limits as the row's: three DBT volumes of one public collection (dbts_a1 and dbts_c1 12-bit, dbts_b1 10-bit); liver B-mode cines uscine_crc1-3 (21-28 frames) and the prostate sweep ustrus_1 (280 frames); no breast cine; one 4-core cloud host, headless Chromium, software decode, no Firefox; the LTE form on the userspace relay, link-bound; nothing here is a phone claim.

**No blocker.** Every pick of the registered rule and every prediction's verdict was re-derived from the rows. One finding changes what the owner should be asked (M1), and six minor ones correct numbers in the result (m1-m6).

**What holds (R).**
1. Rule 1, computed from `coded-dbt.jsonl.gz` (each frame's `err_noise_band` / the series' `sigma`, the worst frame, the 1.03 bar, ties to fewer bytes): dbts_a1 Q 8 G 1 (worst 1.0212), dbts_c1 Q 8 G 1 (1.0049), dbts_b1 Q 12 G 8 (1.0004; Q 12 G 1 0.999, G 8 has fewer bytes). Bits stored 12, 12, 10, as claimed. Bytes x0.435 and the LTE fill x0.466 (paired A/A x1.001) match the rows.
2. Rule 2's gate, from `coded-us.jsonl.gz`: rho's median 0.835, 0.875, 0.832, 0.506; e_N median / (Delta / sqrt 12) at Q 8 0.602, 0.612, 0.606, 0.887. Every clip fails. ustrus_1's rho misses by 0.006, but the outcome cannot change: no ultrasound cell passes 1.03 even at Q 8 (worst 1.133-1.318), so a passed gate would also leave Q 8.
3. Rule 3: G 16 fails the element's gate on every clip (late 34.4-57.0 % against <= 5 %; ustrus_1's median step 32.8 ms against 31). The A/A on lateness is within 0.8 points (18.3/19.1, 23.5/23.8, 15.6/15.6, 34.9/35.1 %), far below the differences.
4. Rule 4's byte, PSNR, e_N/sigma and fill ranges match the rows against Q 8 G 1.
5. Method: the coded rows (b1 last at 14:02) were pushed before the first timing row (14:06), the coordinator's change 2. The 4:2:0 cells were run, change 1. The Williams order is balanced, with the base before its A/A copy in 3 to 5 of 8 rounds per set and decoder. 1 040 streams = 3 x 7 x 2 x 8 + 4 x 11 x 2 x 8. The hash mutant fails one frame in each of its 10 streams. The unshaped fill is called host-bound, and b1's decode (59-118 ms a frame) is called slower than the frame period, so no claim goes past the host.

**M1 (D, not a blocker; the rule was applied as registered): the 10-bit proposal should be Q 12 G 1, or state G 8's cost.** The tie rule picks G 8 for 6.2 % fewer bytes (10.88 to 10.20 MB; LTE fill x0.492 to x0.466 of the base, about 107 ms). On this host that costs a group's decode on every jump: WebCodecs 65 to 346 ms, dav1d 76 to 559 ms. In-order decode is also slower, WebCodecs 58.6 to 64.6 ms and dav1d 75.4 to 117.8 ms a frame. The same holds on a1 and c1. DBT's provisional design is single frames for this reason. The result lists the jump cost under item 5 but does not connect it to the proposal. Recommendation: propose 10-bit Q 12 G 1, and keep G 8 as an open trade for MODES-ONE.

**Minor.**
* m1 (R): the decode prediction's verdicts sit inside the A/A spread. Read paired by round (the interleaved reading), Q 24 against Q 8 at G 8, 4:0:0: WebCodecs falls 30.5-36.8 % on all four clips (disproved on 4, not 2), and dav1d 17-31 %. The paired A/A medians run 0.94-1.06. In 4:2:0, dav1d falls 15-21 % (held on all four) and WebCodecs 28-38 %. Read it as: WebCodecs falls about 30-37 %, at the line; dav1d under it. No decision rests on this.
* m2 (R): "G 8 itself is late on 12-35 % ... against <= 2.7 % on element-step's synthetic clip". The 2.7 % is Firefox's; Chromium's at G 8 is **0.3 %** (`claude/us-element:docs/video-containers/evidence/element-step.md`, its table and the paragraph below it). Q 8 G 8's own range here is 15.6-34.9 %; 12 % is Q 12's. The gap is larger than the result says. The same wording is in `docs/lines/codecs.md`, which now has the correction beside it.
* m3 (R): "against 59 and 75 ms at G 1": WebCodecs' G 1 **jump** is 65.1 ms. 58.6 is its in-order median.
* m4 (R): rule 4 says "against the faithful pick's"; the result compares with Q 8 G 1. On dbts_b1 the pick is Q 12 G 8. Against it, (16, 8) is x0.457 of its bytes with fill x0.52, and (24, 16) is x0.159 with fill x0.26.
* m5 (R): G 16's saving on uscine_crc2 is 15.2 % in 4:0:0 and 15.0 % in 4:2:0. It passes the byte criterion in both layouts, so "saves 15-25 %, disproved" holds on 1 of 4 clips.
* m6 (R): dbts_b1 Q 12 G 8's LTE fill has 7 visits, not 8.
* n1 (T): with a deterministic encoder the coded A/A is zero, so rule 2's fallback ("no worse than Q 8 beyond the A/A") can only pick the base. That is a property of the protocol worth knowing before reusing the rule.

**For the owner, in plain words.** I checked the measurement of how hard the first, compressed copy of a slice can be squeezed, recomputing every number from its raw files. Its conclusions stand. Two 12-bit tomosynthesis scanners stay at today's setting. The 10-bit scanner can take a coarser setting and still pass our noise yardstick, which halves the copy and its arrival time on a phone-like link. Ultrasound stays as it is. One thing to change before you are asked: the coarser 10-bit setting was paired with grouping 8 slices together. That saves only 6 % more. But jumping to a slice then means decoding its whole group, about 350 ms instead of 65 ms on this machine. The same coarseness with every slice on its own keeps jumps fast and loses almost nothing, so that is what I recommend proposing. The other corrections are small number slips, and one of them makes the video element's lateness on real clips look worse than reported. All of this is one cloud machine and three tomosynthesis volumes; none of it is a phone measurement.
