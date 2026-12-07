state: done
started: 2026-12-07 04:44 UTC
heartbeat: 2026-12-07 04:44 UTC
by: 9snSo962
outputs: this file (findings). Read: claude/cache-cold-read, git diff 93db8c2f8 f0a48b5ff (cache-options.md §8.1, §8.2, §8.4, §8.5, §8.6; design.md's line; lines/client.md); claude/revisit-cost's revisit-cost.md §2; AOSP HealthInfo.aidl and BatteryService.java (main, fetched 2026-12-07). No merge, no PR, nothing pushed to the row's branch.
## Resume
Done 2026-12-07 04:44 UTC. Nothing to resume. PHONE-ROUND-PREP's need "DECODED-CACHE-PROTOCOL-2-FIX-REVIEW done, no blocker open" is met.
## Findings

**No blocker. B1, m1, N1 and N2 closed, each checked at its source.**

* **B1 closed.** revisit-cost.md §2 on claude/revisit-cost (line 116-119), quoted: cache parts "7 · 0 · 243 · 31" (1, K),
  "7 · 0 · 227 · 34" (1, M), "11 · 1 · 252 · 30" (8, K), "15 · 644 · 339 · 30" (8, M); wire "225 · 123 · 23",
  "221 · 127 · 24", "213 · 123 · 23"; line 106 "CPU-bound there"; line 165 "*Likely, not shown*: no row records how many
  decodes ran at once." Re-derived: 243/123 = 1.98, 227/127 = 1.79, 252/123 = 2.05; x 134 ms = 240-275 ms; less the
  store's ~90 ms = 150-185 ms (*derived*; the contention carried to an 8-core phone labelled an *assumption*). The x2.6
  placed in G 8 M behind 644 ms of queue, as the review asked. §8.4's row now names "the reader's decode given the cores
  first, the refill's held" and says it shortens but does not remove the mid-group step (true: that frame needs the four
  before it), so §8.5's "two alternatives remove it" follows. Rule (i): decodes in flight recorded before any run, the
  wait judged less queued time and less the excess over the same visit's and arm's median lone decode of the same kind;
  a visit with no lone decode reported, not judged. This credits contention to the reader-first alternative, as the
  review required. design.md's line no longer lists "the reader's slice first" as a remover of the mid-group step and
  carries the ~150-185 ms with its alternative. The verdict (not worth a build now) untouched.
* **m1 closed.** 256 MiB / 17 039 360 B = 15.75 -> 15 frames at G 1, 50 - 15 = 35; 16 at G 8 -> 34. 35 x 134 = 4.69 s,
  34 x 134 = 4.56 s; reads 0.75-0.77 s. §8.2 and §8.6's prediction both say 34-35.
* **N1 closed.** The noise-point pointer is now `claude/noise-q-preview:docs/av1/noise-point.md` §S1, the branch-path form.
* **N2 closed.** Column renamed charge, voltage read beside it, energy *derived*; AOSP quotes re-fetched and verbatim:
  HealthInfo.aidl "Instantaneous battery capacity in µA-h", "Instantaneous battery voltage in millivolts (mV).",
  "Instantaneous battery temperature in tenths of degrees Celsius"; BatteryService.java prints "  Charge counter: ",
  "  voltage: ", "  temperature: ". +-1 degree = +-10 units right. The dry run records the counter's step; the S23's build
  not checked against main is said.
* **Nothing else changed**: the diff touches only these points and their carried lines; every replaced text is quoted in
  a dated *Corrected* note (the model of disk-access.md §2). Stale phrasing survives only inside those quotes.
* Checks on f0a48b5ff: scripts/check_links.py 392 files, 0 unresolved; check_personal_paths.sh "No personal path".
  Documents only; the gate not owed.

**n1 (nit, no action)**: docs/lines/client.md keeps the earlier entry's words "the queueing credited to the
reader's-slice-first alternative"; the new entry below it states the fix, which is how a line doc reads.

Fixtures and limits: a reading review; nothing run or timed. The numbers are REVISIT-COST's (one 4-vCPU cloud host,
headless Chromium, software decode, dbts_b1 only) and §3's phone decode (one phone); the phone's contention is an
assumption until §8.6's cells run.
## Result
DECODED-CACHE-PROTOCOL-2-FIX-REVIEW done: no blocker; B1, m1, N1, N2 closed at their sources; one nit, no action.
For the owner: the fix to the decoded-picture store's test plan is right. The plan now says correctly why a step back
took twice as long in the cloud test: the slice did not wait in line, it shared the processor with three other decodes.
Giving your slice the processor first would remove most of that cost, worth about 150 to 185 ms a step on the phone
(worked out on paper, not measured). The test now records how many decodes ran at once, so a store is not credited
with what simple scheduling would give. The battery column is charge with voltage beside it, temperature in tenths of a
degree. The recommendation stands: no store of decoded pictures for now. Nothing is asked of you; the phone round's
preparation (PHONE-ROUND-PREP) no longer waits on this.
