# STOP-KEEP-REACH-REVIEW: findings (2026-12-22)

Blind review of `claude/stop-keep-reach` `c1f4a5123` (draft PR 664 into `claude/jump-wait`) against STOP-KEEP-REACH's
brief and §Reviews of `docs/queue-measure-2026-12-22.md`. The reviewer wrote none of the work.

## What was checked, and held

* **The test** (`downloader.test.mjs`, *a jump stops the keep part past its reach*), *measured* in this container, Node,
  the committed `client/decode/wasm/built` (so the cache's tests ran, not skipped): passes on the branch; fails on the
  parent `c795c2248`'s `downloader.js` ("…stopped, … ()"). Mutants of the change, each run in full:
  groups not widened (`new Set(keepReach())`) killed by the new test; the whole keep order spared again killed by it;
  the reach dropped from the spare set killed by it; `order.has` dropped killed by it and an older test; `waitedOn`
  dropped killed by an older test; reach −1 killed (four checks); reach +1 killed only by the keep part's older tests.
* **The page before the rows.** §8's protocol is `819153f2f` (18:48 UTC), an ancestor of the first rows' commit `af48c9f2c`;
  the first counted row is stamped 19:24 UTC, the smoke `22a260c96` before it. Since `819153f2f` the rig changed only
  `README.md`'s `DIR` (absolute); `run.mjs`, `summary.py`, `no-stop.patch` are byte-identical. `no-stop.patch` removes
  exactly the `stopFrames` call.
* **The rows are what the page says**: 192 visits, 16 rounds × 2 cells × 6 arms, each round a permutation of the six
  arms, 6 distinct orders (Williams), the same in both cells; 2 void (SCROLL `N` r4, `N2` r8), as the page says.
* **The verdict recomputed** by `recompute.py` here (independent of `summary.py`): JUMP medians N 722.5, N2 579, S 1051,
  W 1241, WS 665.5, WC 664.5 ms; slow-mode counts 7, 6, 11, 11, 6, 5 of 16; noise 143.5 ms and 2; S worse than N
  (+328.5 ms, +4), WC and WS no worse than W. **Outcome DROP**, as the page says. Fisher one-sided S>N 0.143, W>WC 0.038,
  pooled 22/48 vs 24/48 0.730: as the page says.
* Scope stays inside the fixtures (one series, one 20 Mbit/s 40 ms link, no loss, one 4-vCPU container, headless
  Chromium, software decode); no time quoted as a phone's. Comment budget ok.
* Gate: `check_personal_paths` red on `lab/htj2k-transports/rows/pilot-2/b3-40-pilot.jsonl` (a CI runner's path) and
  `check_links` 3 unresolved (`docs/cloud-queue.md`, `docs/av1/queue.md`): both the same on the parent `c795c2248`, not
  this change.

## Blocker

**B1. §8's DROP outcome is not enacted.** The protocol pushed before the rows says, for DROP: "the stop is not proposed
for the product's viewer; the call is removed from the downloader, the reason named". The brief says "the stop stays
proposed only if, on the viewer, JUMP's slow-mode share and median are no worse than without it beyond the A/A gap" —
it was worse by that letter. The branch keeps the call and leaves keep-or-remove to the owner. The page's reason — removing
the call would remove the cap, which the brief says lands — reads the brief's two options as exclusive; they are in
sequence: (1) is the cap on the stop, (2) decides whether the stop stays at all. The page's own reading (*derived*) is
"no effect of the stop on the jump is shown, either way", and the file's rule *The real thing* makes the viewer, not the
stand-in page, the judge of a reader's wait: by `CLAUDE.md` (at equal functionality the simpler code wins) that also
favours removal. "An existing protocol is run as written", and "open" is not an action. Fix row appended.

## Minor

* **m1.** The new test does not kill the stop's reach +1 within a group (frame 30 joins group 28–31, already spared); only
  the keep part's older tests catch +1, and they test `serveKeep`, not the stop. Moot if B1 removes the call.
* **m2.** The page calls §8's slow-mode floor (2) below a binomial's spread at n 16 — true, and written before the rows,
  kept: fine. The pooled and with-history Fisher values are post-hoc and labelled *derived*; the result line should keep
  the rule's outcome first and the reading second (it does on the page; the line doc's "no effect … shown, so by §8's rule
  it is not proposed" conflates them — reword with B1).

## Verdict

Not ready to merge: B1. STOP-KEEP-REACH-FIX and its review appended.
