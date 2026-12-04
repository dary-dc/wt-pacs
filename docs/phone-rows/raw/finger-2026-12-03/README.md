# The finger check's first run on a phone, 2026-12-03: what its numbers mean

One Android phone, strong Wi-Fi, `dbts_b1-q8-g1` (50 slices), the owner's hand; `rows.jsonl`, `summary.json` and `answers.json` as the
run wrote them, kept unchanged. Three faults of the tool that wrote them (`lab/devices/finger.py` before `1cc2bc13f`) change how two of
their numbers read. **Corrected 2026-12-04** (FINGER-CHECK-READ); the tool is fixed, the rows are not rewritten.

**1. A wait was measured to the next paint of the slice, on any later pass.** `waitMs` paired each ask with the first paint of that slice
landing after it, even one many asks later. An ask overtaken by the next before a paint of it began was *passed*, not waiting. So the five
fast flicks' **3 372 ms longest wait (and 329 ms median) is not a stall**: they are slices asked on one pass and painted on another. The rows
keep no times, so the corrected waits cannot be computed from them; what they allow (*derived*: a paint serves at most one ask):

| gesture | asks | paints | asks shown, at most |
| --- | --- | --- | --- |
| hand: a quick drag down, a third of the screen | 23 | 6 | 6 (26 %) |
| hand: five fast flicks | 347 | 66 | 66 (19 %) |
| no hand: past the last slice, end to end | 50 | 20 | 20 (40 %) |
| no hand: past the first slice | 49 | 21 | 21 (43 %) |

The slow drags and the zigzag painted every slice they asked (10, 12, 23 and 28 asks), their waits 22 to 28 ms median, 66 ms longest.

**2. The memory was every Chrome renderer on the phone, each counted four times.** `rendererMiB` (2 381 at the start, 1 986 at the end)
summed every line of `dumpsys meminfo` that named a `com.android.chrome:sandboxed_process`; the report lists each process in four sections
(RSS by process, RSS by OOM adjustment, PSS by process, PSS by OOM adjustment; found by the run's session, not re-read here). So the sum is
2 × (ΣRSS + ΣPSS), and a quarter of it, **about 595 and 497 MiB, is the mean of RSS and PSS over every renderer, other tabs included**
(*derived*); it is not the viewer's PSS. The tool now reads the viewer's own process by its id, once, PSS and RSS apart. `memAvailableMiB`
(1 707 → 2 013) is `/proc/meminfo`'s and stands.

**3. The instructions.** The first ("drag slowly up until slice 20") could not be done from slice 5, where the first half ends; the fifth
began at slice 48 of the 50 it drives towards. The hand reached slice 20 by dragging down, so its row stands as a slow drag. The tool now sets
each instruction's starting slice.

No other kit here sums `dumpsys meminfo`: `lab/devices/round.py` and `resources.sh` (on `claude/phone-run-2`) read each Chrome process's
`/proc/<pid>/status` once (VmRSS, VmSwap), by process name; whether its published figures picked the viewer's process alone is not checked
here.
