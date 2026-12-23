# ON-DEMAND-FROM-KEPT-FIX-REVIEW (2026-12-23)

Reviewed: `claude/on-demand-from-kept` at `938c4f807` (PR 702 into `claude/release-v0`) against the brief and
`docs/queue/ON-DEMAND-FROM-KEPT-REVIEW/` (review, advocates' notes, patches). Blind: this session wrote none of the work, nor
the review it fixes. Nothing run but the recompute and the gate's steps this container can run.

## The corrections (`b06c721ac`) against the rows and the advocates' notes

* B1: §3 *Outside the bar*, the plain-words paragraph and `design.md`'s *Open* line now say that on a 64-frame series inside
  the 128-frame window (256 MiB ÷ 2 MiB) the submitted (c) is *nearby*, unrun; each matches `advocate-c.md` §1 (lines 28–32).
  The struck "only (c) helps" is quoted in the correction, not dropped (CLAUDE.md §Docs).
* m1: (a)'s loss scoped to software GL's paint, "cannot clear a `downShown` bar by construction", "its advocate found no
  better form": `advocate-a.md` §2 ("no a-best.patch") and the review's note. GPU case labelled *theory*.
* m2: (b) "a memory option", "two, counting the one on screen", "rewrites three of 79 tests", "that file stops at the first,
  which never settles": `advocate-b.md` lines 14–20, the three tests named as there.
* m3: the rest cell a fully decoded *nearby*, its decodes before `before = cpu()` and `from`: `run.mjs` `scroll()` reads so.
* n1: `cpuBusy` 0.4451 in `rows/g1024.jsonl` (recomputed): 0.45.

## The measurement (§Reviews)

* **Pushed first.** §4 committed at `ead779925` 06:46:33, pushed 06:46:35 (the repository's activity log); the first
  counted row is stamped 06:48:35. Nothing under `lab/`, `client/` or `server/` changed after it but the rows.
* **Rows are what the page says.** 135 runs a series (5 rounds × 27 cells); every round's order equals mulberry32(20261224 +
  round)'s shuffle of the arms `today, aa, nearby, c, c8`, found by trying every arm order ([`recompute.py`](recompute.py));
  126 and 382 steps; no error, no frame short of kept, every run settled.
* **Recomputed.** Every cell of §4.2's table, the A/A spreads (0.063, 0.027), the open's cost (`heldAtFirstStep` 1 / 8 /
  64 or 128), `heldPeak` (64, 128), `decodedPerStep` (0.44–0.50, 0.65–0.67) and `cpuBusy` ≤ 0.433 match a script written
  from §2's and §4's definitions, not from `summary.mjs`. The ties hold as written: 0.968 vs 1.000 within 0.127; 0.948 vs
  1.000 within 0.054 by 0.002.
* **`c8` is the advocate's patch**: `c8-kept-near.patch` and `advocates/c-best.patch` byte-identical (SHA-256 `c2b53c2e…`),
  wired under `?preset=on-demand` (`run.mjs` `presetOf`). `c-from-kept.patch` unchanged since §3's protocol.
* **Inside the fixtures?** Yes: one host, two synthetic g1024 series kept whole, full sweeps; the Scope names what is not run.
* **Any arm below its best?** `c8` is the advocate's best form, run unchanged; `nearby` is the release's preset; (a) and (b)
  were found at their best by the previous review and are not rerun, rightly (neither changes what is decoded ahead).

## Blockers

None.

## Minor (for the file's gathering row; no fix row)

* m1. `toFrame0Ms`: by §4's own rule ("refuted if … later by more than twice the spread") `c8` on the 192's gated cell is
  25 ms later against twice the A/A spread of 33 ms: not refuted there; the page compares with one spread. The direction
  holds (every `c8` cell of both series is later than today's, 24–63 ms), so: say "refuted for `nearby` and `c` on both and
  `c8` on the 64; `c8` on the 192 within twice the spread", and scope "25–40 ms" (`design.md`, the verdict) to the gated cells.
* m2. `design.md` says §4 ran on "the same host"; §4's Scope says it "ran faster than §3's". A host of the same shape.
* m3. §4.2's "§2.1's bound was decoders competing with the paint, not the paint alone" is labelled *measured*; what is
  measured is `c8` 1.00 at 40/s; the cause is *theory*.
* n1. `docs/lines/client.md`'s row still reads "owed its review"; left as written (not this row's branch).

Gate: `scripts/gate.sh --quick` stops at its prerequisites (the WASM client's build, `client/transport/wasm/pkg`, absent;
not built here: a worker installs nothing), as the fix's did; `comment_budget.sh` passes; `run.mjs` parses.

Ready to merge: `claude/on-demand-from-kept`, `938c4f807` (into `claude/release-v0`, by the merge rule's reviewing row; not
merged here).
