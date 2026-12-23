# ON-DEMAND-FROM-KEPT-REVIEW (2026-12-23)

Reviewed: `claude/on-demand-from-kept` at `d37bb2803` (PR 702 into `claude/release-v0`),
`docs/client/evidence/on-demand-past-the-decoder.md`, `lab/on-demand-scroll/`, `lab/viewer/hooks.js`, the `docs/client/design.md`
*Open* line and `docs/lines/client.md`. Blind: this session wrote none of it.

## Advocates (before the verdict)

Three fresh sessions, one per option, each given a copy of the branch with the page cut before §3, no rows, `design.md` and
the line doc at the release's: [`advocates/`](advocates/). None saw a result. The reviewer read §3 while they worked; their
notes were not changed after.

* **(a) nearer** ([`advocate-a.md`](advocates/advocate-a.md)): the patch is the option's best form on this code (the reader's own
  frame is chosen first, the want and the downloader's drop unchanged); no better patch. `downShown` cannot rise under (a) by
  construction, so the bar is one it cannot clear; its benefit is `downPaints` alone. Blind prediction: `downShown` within 0.05 of
  today's. *Refuted by the rows*: 0.22 against 0.52 at 30/s. The loss is bigger than a paint was predicted to cost: on this host a
  1024² upload goes through software GL, the same path the page names as the 40/s bound, so a late paint takes the slot the
  reader's frame lands in. *Theory*: on a GPU the paint is cheaper and (a)'s loss smaller; not measured. So (a) loses to the host's
  paint cost, not to its implementation; the page should say so and scope it.
* **(b) let go** ([`advocate-b.md`](advocates/advocate-b.md)): the patch is correct; no blank (the view worker keeps the frame on
  screen). Going down it runs today's path, so it cannot gain `downShown`; it is a memory option (on demand's own promise, "only
  the frame you look at", `client/view/presets.js:8`), which a 64-frame series inside the window cannot show. Under the patch
  `controller.test.mjs` (79/79 on the release) stops at a test that never settles (reproduced here); the advocate counts three
  of 79 failing (they assert today's keep-everything): "3 / 1 lines" understates a build.
  A two-frame form (`b-best.patch`) moves `backShown` by at most 1/63 (theory).
* **(c) from kept** ([`advocate-c.md`](advocates/advocate-c.md)): the patch does what §1 says; the reader's first frame rides the
  opening want alone. But the memory window is 128 frames on g1024 (256 MiB ÷ 2 MiB), the series 64: **on this fixture the
  submitted (c) is the *nearby* preset**, the whole series decoded at the open. There is no *nearby* arm, so the run cannot tell
  (c) from choosing *nearby*. On a series longer than the window it would hold 256 MiB and decode ~128 frames at every open
  (theory). A bounded form (`c-best.patch`, +11/−2: 8 kept frames around the reader; `Infinity` gives the submitted patch; the
  re-want made a no-op outside on demand) keeps memory and decoding near today's (theory). The 1000 ms rest cell shows a fully
  decoded *nearby*, its decodes done before the counted window opens (`run.mjs` 128–133).

## The measurement (§Reviews)

* **Pushed first.** Protocol `0e3e8c958` committed 01:52:41 UTC; the first counted row is stamped 01:53:19, its commit 01:56:47.
  Harness, patches and hooks unchanged between `0e3e8c958` and `d37bb2803`.
* **Rows are what the page says.** 140 g1024 rows (5 rounds × 28 cells), 84 ct512 (3 × 28); each round's order equals
  mulberry32(20261223 + round)'s shuffle, recomputed independently ([`recompute/recompute.py`](recompute/recompute.py)); every
  row `kept` 64, no page error.
* **Recomputed.** Every number of §3's table, its per-round lines, `downPaints`, `decodedPerStep` and §3.1 match a script written
  from the page's definitions, not from `summary.mjs` ([`recompute/`](recompute/)). `cpuBusy` peaks at 0.45, not 0.44 (n1).
* **Inside the fixtures?** The verdict by the bar (none clears) stands: at 20/s today is 0.94, A/A 0.87, so twice the spread
  (0.13) and the 0.10 gain both exceed the headroom (0.06). The page names that error and keeps the bar: right.
  Outside the bar, "only (c) improves the fast scroll" holds on these rows but is a claim about *nearby* on a series inside the
  window (B1).
* **Any arm below its best?** (a): no, at its best (above). (b): at its best for this scroll. (c): its submitted form is the
  unbounded one; the bounded form is unrun (B1).

## Blocker

**B1.** The owner is asked "build (c), yes or no" from a fixture on which (c) equals the existing *nearby* preset and its cost
(memory held, decodes at the open on a series past the window) cannot appear. The page's *Outside the bar* paragraph, its
plain-words paragraph and `design.md`'s *Open* line say "only (c) helps" without that. Fix: correct those in place (dated, CLAUDE.md
§Docs), and, as the decision's own measurement, run today, *nearby*, (c) as submitted and (c) bounded on g1024 and on a series
longer than the window, pre-registered with a bar that has headroom, `held` and time to frame 0 measured: ON-DEMAND-FROM-KEPT-FIX.

## Minor

* m1. (a)'s verdict reads "fewer of the reader's own frames"; scope it to software GL's paint cost (the advocate's refuted
  prediction) and say (a) cannot clear a `downShown` bar by construction.
* m2. (b)'s verdict: "not a fix for the fast scroll, by design; the memory case open", and the three tests a build rewrites.
* m3. The 1000 ms rest cell of (c) is a fully decoded *nearby*; say so beside it.
* n1. `cpuBusy` at most 0.45 (0.44 in the page).

Not merged. The line doc `docs/lines/client.md` on the branch is left as the work wrote it; the fix row updates it.
