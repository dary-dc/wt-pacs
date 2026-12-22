# WINDOW-HELD-CAUSE-REVIEW · findings · 2026-12-22

Blind review (§Reviews, `docs/queue-measure-2026-12-22.md`) of `claude/window-held-cause` at `31811238f`, draft PR 655
(`send-window-held.md` §The cause and its results; `lab/transport-waste/cause_summary.py`, `run.mjs`/`session.js` `TRACE=1`,
rows `cause-*.jsonl`, `cause-summary.txt`). The reviewer wrote none of it.

## What holds (checked)

* **Pre-registered before its rows.** `89f3f8ca7` was pushed 18:11:38 UTC (GitHub's push record); the first visit's row
  was written 18:12:49 after a ~53 s visit, so it began after the push. The pre-registered text is unchanged since, but
  for its heading's time, corrected in place with a note.
* **The summary recomputes.** `python3 -I lab/transport-waste/cause_summary.py lab/transport-waste/rows/cause-*.jsonl`
  reproduces `cause-summary.txt` line for line (only the files' order differs). The rows' commits (`89f3f8ca7`,
  `b2256fade`, `811c6d8f5`) differ only by rows and the summary script; the rig is the same. D and W alternate
  D,W / W,D / D,W in each form; no miss.
* **`b81cd4b3a`'s rewrite of the rows** only appended `sent_bytes`, `lost_bytes` to each path sample: every other field
  of every row is byte-identical to the rows as first pushed (checked).
* **20M exact's test applied as written.** D's queue + admit per round 0.90, 1.19, 2.15 s; W's 1.63, 1.76, 1.90 s: inside
  D's range, so (1) is refuted by its own rule; (2)'s refutation (W above 2.15 + 0.60 s) not met. No far-ask frame on
  20M has a second server row, so the matching defect below does not touch this table. cwnd over the 3 s before W's far
  ask 0.325–0.350 MB (recomputed).
* **The derived byte counts recompute.** A frame is 0.464 MB on the view series and 2.148 MB on the exact (session bytes
  ÷ frames), so 22 / 5–7 frames written twice are 10.2 / 2.3–3.3 MB and 9 / 6 are 19.3 / 12.9 MB. On 20M the session's
  109.6 MB plus those copies is 128.9 / 122.5 MB, against 129.3–129.7 / 123.0–123.1 MB on the wire: every copy went out
  in both arms there. On 5M-loss the fill delivered 15.7 MB (D) and 17.5–18.5 MB (W) not lost (path samples over the fill).
* **100M-deep**: cwnd peaks 12.1 / 7.8 MB (W) and 1.1–4.0 MB (D) as the page says; (1)'s prediction hit.
* `server/` untouched; comment budget ok; lab changes are behind `TRACE=1`, which refuses to run without `FRESH=1`.

## Findings

**B1 · `cause_summary.py` matches an ask to the first server row of its frame, not its own.** `asks_on_wall` takes,
for each `ask written` line, the earliest unmatched row with that frame index. When the fill was writing that frame as
the ask arrived, the server writes it twice and the ask's own row is the *later* one: its `t_serve + read` lies within
1 ms of the `ask written` line, the earlier row's 177–566 ms before it on 100M-deep and 9.2–9.3 s on 5M-loss (residuals per visit, from the
unambiguous asks' offset). Affected: every 100M-deep visit's far ask but W round 0, and 5M-loss D's second fill ask
(not its far ask). Matching the nearest row instead (`docs/queue/WINDOW-HELD-CAUSE-REVIEW/cause_summary_nearest.py`,
a 6-line change, run on the same rows) changes, on 100M-deep: D's far ask admit 177 → **0** ms, wire 21/128/−72 →
**199/305/105** ms (the −72 ms the page reads as alignment error was this mismatch); W's admit 291 → **427** ms, wire 336
→ **201** ms; fills handed and fill `write_us` shift by one frame; 5M-loss D's fill `write_us` 13.75 → 13.95 s. No number
the page quotes changes, but `cause-summary.txt` is cited as the page's source and carries the wrong segments, and the
§Alignment sentence rests on one of them: with the nearest match, the smallest wire segment is 105 ms and nothing on these
rows measures an alignment error. The 20M segments are unchanged.

**B2 · 20M exact: a third of W's extra far-ask time is the ask waiting for room in W's window, and the page calls the
cause "not the window's".** By the page's own segment definitions, *admit* is "the ask's own wait for room": W's 1 126–1 153 ms
against D's 714–765 ms, no overlap, +390 ms of the +1.2 s gap. W's window is cwnd + 0.97 MB ≈ 1.3 MB, smaller than the
2.15 MB frame asked. The sum rule refutes (1) as pre-registered and that stands; but the verdict ("the 20M far ask is not
the window's re-set … unattributed past 'fill bytes share the link'") and the plain words ("its cause is narrowed — the
frame waits while other frames share the link") drop the measured admit gap. The page should say what each segment
shows: admit, W's smaller window (not its re-set; cwnd flat); wire, fill bytes beside the ask; and whether option (1)'s
bounded variant, which caps the window from above only, would change the admit (*theory*: it would not). The verdict
(no rerun now) is not changed by this.

**m1 · 5M-loss: two pre-registered quantities are recorded but not reported.** §The cause says the fill's summed
`write_us` and packets lost ÷ sent are recorded, and (1)'s prediction there begins "W's summed fill `write_us` exceeds
D's by about the fill's gap (3 s)". The rows give W 23.6–25.1 s against D 13.7–13.8 s (+10 s, not about 3), and loss over
the fill W 0.04 / 0.51 / 0.04 against D 0.01 (W round 1 lost 13 583 of 26 410 packets, 19.6 of 38.1 MB sent). The page
reports only the send-rate half. Report both and what they mean: the fill delivered 4.96–4.98 Mbit/s in both arms (link
bound), so writer-held time is not fill time; W's extra sending is congestive loss at the relay's queue.

**m2 · "at the 4.4 Mbit/s the fill ran at".** The path samples give 4.96–4.98 Mbit/s delivered over the fill in all six
visits; 1.78 MB at that rate is 2.9 s, still about the 3.0 s gap. The number should be the measured one.

**m3 · "every number below is in `cause-summary.txt`".** The MB of frames written twice, the 23.2 MB fill, the link rates
and the cwnd over the 3 s before the far ask are derived elsewhere (they recompute: above). Either add them to the summary
or label them *derived* with how.

**m4 · The path bytes' merge step is not committed.** The byte counters were joined to the rows after the run from path
files left in the run's temporary directory, matched by first sample time; the step is not in the branch. Verified here
only as "nothing else changed". One sentence on the page saying the join is not reproducible from the branch.

**m5 · Merge.** PR 655 stacks on PR 651 (`claude/window-follows-cwnd`, open, not in `claude/release-v0`) and conflicts
with `claude/release-v0` in `docs/lines/transport.md` only. No CI gate ran on `31811238f` (not pushed to a
`claude/release-*` branch, §Merges of `queue-network-change-2026-12-20.md`); the worker's `--quick` gate stopped at its
prerequisites (no `wasm-pack` in that container), as does this one's. Lab and docs only; nothing in `server/`.

## Verdict

Not ready to merge: **B1** and **B2** are corrections to the evidence page and its committed summary, not to the
verdict, which stands on these forms and fixtures (a bounded variant not worth a rerun before the frames written twice
are gone; memory stays at quinn's 10 MB). Appended: **WINDOW-HELD-CAUSE-FIX** (B1, B2, m1–m4 on `claude/window-held-cause`,
no new run) and **WINDOW-HELD-CAUSE-FIX-REVIEW**.
