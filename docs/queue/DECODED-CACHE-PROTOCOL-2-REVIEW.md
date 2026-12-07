state: done
started: 2026-12-07 03:38 UTC
heartbeat: 2026-12-07 03:39 UTC
by: Jnm8QQUu
outputs: this file (findings); docs/queue-2026-11-30.md: DECODED-CACHE-PROTOCOL-2-FIX and -FIX-REVIEW appended (rows and briefs), PHONE-ROUND-PREP's needs wait on the re-review. Read: claude/cache-cold-read 93db8c2f8 (git diff a10945a3b..93db8c2f8: cache-options.md, design.md, lines/client.md), claude/revisit-cost's revisit-cost.md §2, claude/noise-q-preview's noise-point.md §S1, snr-preview.md, client/decode/av1-webcodecs.js readFrame at 93db8c2f8, DECODED-CACHE-WORTH-REVIEW. No merge, no PR, nothing pushed to the row's branch.
## Resume
Done 2026-12-07 03:39 UTC. Nothing to resume. Next: DECODED-CACHE-PROTOCOL-2-FIX (another session), then -FIX-REVIEW (a session that wrote neither).
## Findings

**Checked and holding** (each re-done here):

* The brief's three points are in §8.6 before any run: the view only (scope bullet), movement 6 the steady state with CPU,
  energy and heat columns, D1, D3 and DW readers on a reopen. §8.6's amendment says it was made before any build or run;
  no rows exist for §8 on the branch.
* Bytes: 2560 x 3328 x 2 = 17 039 360 B; x 50 = 852 MB; 852 / 23.2 = 36.7 (37x); 852 / 12.5 = 68.2 (68x, noise-point.md
  §S1 on claude/noise-q-preview reads 12.50 for dbts_b1 at Q 11); 852 / 107.4 = 7.9x (snr-preview.md line 120, 107 407 602 B).
  Two bytes a sample: readFrame (av1-webcodecs.js line 178) takes Uint16Array when bits > 8. 60 % of 128 GB = 76.8 GB:
  / 875.2 MB = 88, / 23.2 MB = 3 310, / 12.5 MB = 6 144. All match.
* Wear: 1.46 MiB/s x 86 400 s = 132.3 GB; / 0.852 = 155. Match (DECODED-CACHE-WORTH-REVIEW's N1 closed).
* §8.1's table: 5 x 134 = 670, - 90 = 580; 8 x 134 = 1 072; 16 x 90 = 1.44 s, 0.76 - 1.44 = -0.68; 16/21 = 0.76 s; 272 MB /
  0.76 s = 358 MB/s; D3/DW 16/3 x 90 = 0.48 s, 272 MB / 250 MB/s = 1.09 s. Steady state 34 x 134 = 4.56 s, 34 x 22 = 0.75 s;
  1 GiB / 17.04 MB = 63. All match (N2, N3 closed).
* §7.2's saturation (0.78, 1.14, 1.15 GB/s; two readers saturate) quoted rightly in §8.6.
* Android quotes, fetched 2026-12-07 from developer.android.com (BatteryManager, PowerManager, tools/adb): all five
  verbatim.
* scripts/check_links.py on 93db8c2f8: 392 files, 0 unresolved. Documents only; gate not owed.

**B1 (blocker): the correction of M1 names the wrong mechanism, and rule (i)'s amendment does not cover the real one.**
§8.1's first row and its *Corrected* note, §8.5 and design.md say the cache's decode is "queued behind the refill" and the
saving is "~44 ms only once the reader's slice is decoded first", and rule (i) is now "judged on the wait less its queued
time". revisit-cost.md §2's own parts columns (claude/revisit-cost) read, for the cache: G 1 K "7 · 0 · 243 · 31", G 1 M
"7 · 0 · 227 · 34", G 8 K "11 · 1 · 252 · 30", against the wire's decodes 123, 127, 123; and the page says "During a
refill three decoders share those three cores with the page and the servers: **the host is CPU-bound there**". So at G 1
and at the keyframe the frame is not queued (0-1 ms): its own decode runs 1.8-2.0x slower beside the refill's decodes
(*derived*). Decoding the reader's slice first would leave that, and "wait less queued time" subtracts nothing from it, so
rule (i) can still be met by contention that an alternative (the reader's decode given the cores, the refill held) would
remove: the hole M2 meant to close. The range is also borrowed from the wrong cell: 339 ms (x2.6) is G 8 M's decode, behind
644 ms of queue. From the cells that apply, 227-252 against 123-127 is x1.79-2.05, ~240-275 ms on the phone, **~150-185 ms
saved** (*derived*; the host's contention carried to an 8-core phone is an *assumption*), not 145-260. Fix: restate the
mechanism and the range; name the alternative as priority of the reader's decode over the refill's; amend (i) so contention
is credited to that alternative as queueing is (e.g. judged on steps with no refill running, or with the decodes in flight
recorded beside the queued time), before any run. The verdict (not worth a build now) is not touched.

**m1**: "Each pass back ... past a 16-frame window decodes ~34 frames, at either G": at G 1 the window is 15 frames (256
MiB / 17.04 MB = 15.75; the two-group floor makes 16 only at G 8), so 35 there; the conclusion is unchanged.
**N1**: `../../av1/noise-point.md` §S1 "on claude/noise-q-preview" resolves to this branch's noise-point.md, which has no §S1;
93db8c2f8 already moved revisit-cost's pointer to the branch-path form for that reason; do the same here.
**N2**: the "energy" column is the charge counter, "Battery capacity in microampere-hours": charge, not energy; record
`dumpsys battery`'s voltage with it or name the column charge. The ±1 °C rule needs the temperature's unit (dumpsys reports
tenths of a degree: from experience, *not sourced here*). The counter's step on the S23 is unknown, and ten minutes may move
it by only tens of mAh (*theory*): the dry run records its step.

Fixtures and limits: a reading review; nothing run or timed. Every number checked is the row's sources' (REVISIT-COST: one
4-vCPU cloud host, headless Chromium, software decode, dbts_b1 only; CACHE-COLD-READ the same host; cell S one phone;
NOISE-Q-PREVIEW's bytes). Five outside quotes re-fetched; Zhang et al. and web.dev not re-fetched (checked by the last review).
## Result
DECODED-CACHE-PROTOCOL-2-REVIEW done 2026-12-07: one blocker, fix loop appended (DECODED-CACHE-PROTOCOL-2-FIX, -FIX-REVIEW;
PHONE-ROUND-PREP waits on the re-review).
1. The owner's three points are in the protocol before any run, and every figure re-derived matches: 37x and 68x, 88
   series, 132 GB a day, 1.44 s, the readers' 0.48-1.09 s and 358 MB/s, the steady state's 4.6 s; five Android quotes verbatim.
2. B1: the extra cost of a revisit from the cache is the refill's decodes competing for the CPU (queue 0 ms in the cited
   cells), not a queue; so "decode the reader's slice first" and the rule's "less its queued time" do not remove it. The
   saving is ~150-185 ms (derived), not 145-260.
3. m1 35 frames at G 1; N1 a link to a section on another branch; N2 charge not energy, the temperature's unit.
For the owner: the plan for testing a store of decoded pictures now has your three points, and its arithmetic checks out.
One explanation in it is wrong, and it matters for the test's rule. When you step back and the viewer decodes the slice
again, that decode took about twice as long as normal in our cloud test. The plan says that is because your slice waits
in line behind others; the test's own breakdown shows it did not wait at all, it ran at the same time as three other
decodes on a busy machine and was slowed by sharing the processor. Putting your slice first in line would not fix that,
giving it the processor first would. So the test's rule is changed before it runs, so that a stored picture is not
credited with a gain that simple scheduling would give for free. No decision is asked of you; the recommendation (no
store for now) is unchanged.
