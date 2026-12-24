# VIEW-MEMORY-BY-DEVICE-REVIEW: findings

Blind review (`docs/queue-measure-2026-12-22.md` §Reviews, measurement) of PR 801, `claude/view-memory-by-device` at
`2de315702`, page `docs/client/evidence/memory-window-by-device.md`, against VIEW-MEMORY-BY-DEVICE's brief. The reviewer
wrote none of it. 2026-12-24.

## What was checked, and how

* **Pre-registered** (*checked*): the branch was created by the push of `827e9a812` at 2026-12-24T02:24:36Z (GitHub's
  activity API); the first counted row is stamped 02:46:08Z. `git diff 827e9a812 2de315702` leaves §0 identical and
  `lab/view-memory/run.mjs` unchanged; only the README was added. Cells in `lab/order.mjs`'s order per round (`prev` in
  each row), 3 rounds × 20 cells = 60 rows, every cell 3 rows.
* **Rows against the table** (*recomputed* with `recompute.py` here, not the branch's `summary.py`): every live/died count,
  the phase of each death (the rig's `crash.at` is the last phase sampled, so `jump` = died in the cine, `scroll` = in the
  return or jump: the page reads them right), rest, cine peak, view worker's JS, scroll median, back 5 and jump ranges match
  §3's table to the MiB and the ms. 33 deaths, each with `oom_kill` 1–2. PSS by process: browser and helpers 199–222,
  GPU 151–153, renderer 339–1 415, renderer less the view worker 286–400, downloaders' JS 3–6: as §2 says.
* **Gate pieces on the branch** (this container): `check_links.py` 3 unresolved, the same 3 as `claude/release-v0`
  `8d8f81d40` (its tip, the PR's base); comment budget ok; line docs ≤ 12 288 (client.md 12 282). The rest of the gate was
  not run here: a docs-and-lab change; CI's run on the PR is the record.
* **Sources** (§1), two re-read 2026-12-24: web.dev's *monitor total page memory usage* (the three quotes hold verbatim)
  and Android's `ComponentCallbacks2` (the "not notified since API level 34" and API 38 notes hold). Apple's
  `os_proc_available_memory` page could not be fetched (404 to the fetch tool): not re-checked.
* **Fixture claims**: one series, one container, headless Chromium with software GL, no swap, a cgroup v1 limit: stated in
  §0 and §3, and no number is given as a phone's. No arm is below its best on the rig's terms: the windows differ only by
  the rewritten constant (`routed` 2 in every row that opened).

## Blockers

None.

## Major (none blocks the recommendation; each has its action)

* **M1. Brief part 2 is answered for the whole tab, not split.** The brief asks for decoded frames, frames in decode, the
  decoders' WASM heaps, the GPU's copies, the cache's buffers, one downloader against two. The page measures the whole tab
  (the brief's purpose: "the budget is the whole tab's") and says the renderer's 286–400 MiB outside the view worker is
  "not split further"; no arm runs one downloader. *Why nothing is built now:* that part is flat from 4 frames up
  (365–400 MiB) and no form of §4 budgets it, so the decision does not move on it. Owed only if a form ever sizes the
  base; the page should say so in one clause (gathered with the minors).
* **M2. §5's `measureUserAgentSpecificMemory()` "at the load's end" cannot be read at the report's send.** The report is
  sent once, synchronously, when the page turns hidden (`what-a-load-report-sends.md`, *When*), and the API "waits for the
  next garbage collection", forced after "currently ... 20 seconds" (web.dev, re-read). Asked at hidden, it resolves after
  the beacon is gone. *Action:* VIEW-MEMORY-REPORT, whose brief says to follow this review, asks it once at rest after the
  fill (as the rig did) and puts the latest resolved total in the report, or omits the field when none resolved. The other
  §5 fields (`deviceMemory`, the window in frames and MiB, a decoded frame's bytes, `document.wasDiscarded`) are right.

## Minor (one row gathers these; no fix row for them alone)

* m1. "the tab ≈ 430 MiB + 1.08 × the frames held" fits only the 2-frame cell: it under-reads 4 to 39 frames by 58–81 MiB
  (rest 614, 757, 1 044, 1 583 against 542, 683, 963, 1 525). Least squares over the 33 rests: 469 + 1.13 × held; from
  4 frames up about 500 + 1.06 × held (*derived*).
* m2. A cine adds **130–350** MiB above rest (cine peak less rest, same row; the 350 at 2 048 / 512), not 130–330, i.e.
  up to about 13 frames of 26 MiB, not "about ten". In §3, §7's plain words, `design.md` and `what-a-view-asks-for.md`.
* m3. P3's "no exception in the page" is not what the rig observes: it hears the product's `failed` events only, with no
  `pageerror` or worker `error` listener. Say "no `failed` event" (*measured*) and "no exception" as *theory* (a cgroup
  kill on a page fault, not a failed allocation), or add the listeners at the next run.
* m4. §7's "a tab with less than about 1.1 GB died in a cine at 256 MiB" is *derived* from the cine peak of cells that
  lived (up to 1 085); the measured 256 MiB death, at 768 MiB beside the load, came in the fill. Label it so.
* m5. §1's app paragraph gives Android's API 34–37 levels but drops what its raw sources file (line 320) records: from
  API 38, `TRIM_MEMORY_RUNNING_LOW` and `_CRITICAL` are a per-app pressure signal again. It strengthens (c3) in an app;
  one clause.

## Verdict

The page was pushed before its first counted row, its rows are what it says, its table recomputes, and its claims stay
inside a container that it never quotes as a phone. **No blocker. Ready to merge: `claude/view-memory-by-device`,
`2de315702`** (not merged by this row: §Merges). M2 goes to VIEW-MEMORY-REPORT; M1's clause and m1–m5 to the minors row.

**In plain words, for the owner.** The memory study holds up: it fixed its predictions before running, and every number
in its table comes back the same when recomputed from its raw rows. Its advice (keep 256 MiB, do the phone check, add
memory fields to the load report) stands. Two things to correct: one memory reading it suggests for the report would
arrive too late to be sent, so the report should take it earlier in the visit; and a few numbers in the text are a little
off (playback adds up to 350 MB, not 330; the simple formula under-reads by about 70 MB), which change no conclusion.
