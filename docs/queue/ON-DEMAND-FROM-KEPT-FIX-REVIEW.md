state: done
started: 2026-12-23 07:44 UTC
heartbeat: 2026-12-23 07:47 UTC
by: 92CNQQKG
outputs: claude/work-ledger, 567267843, review of PR 702 at 938c4f807

## Plan

Decided: whether PR 702 at `938c4f807` stands as ON-DEMAND-FROM-KEPT-FIX claims; nothing merged, nothing measured anew.
(1) Each sentence of `b06c721ac` (and §3/§4 text after it) read against the rows and `docs/queue/ON-DEMAND-FROM-KEPT-REVIEW/` (review, advocates' notes).
(2) §4's commit time against the first counted row's timestamp in the rows.
(3) The rows recomputed independently (own script from the raw rows), then against the fix's and the review's recompute.py.
(4) The c8 arm byte-compared with `advocates/c-best.patch`; the run's arm wiring read.
(5) §Reviews: claims inside the fixtures; any arm below its best; the bar and the simplest-first rule applied as §4 wrote them.
Out: `docs/queue/ON-DEMAND-FROM-KEPT-FIX-REVIEW/review.md`; blockers append a fix row and its review; minors only, said as minors.

## Resume

2026-12-23 07:45 UTC: 07:55 UTC: claimed, plan pushed; read: corrections vs advocates (match), c8 patch byte-identical (sha c2b53c2e), harness unchanged after ead779925; next: push time via activity API, recompute rows, review.md
2026-12-23 07:44 UTC: claimed. Next: the brief.

## Result

Done. Reviewed `claude/on-demand-from-kept` at `938c4f807` (PR 702), blind: `docs/queue/ON-DEMAND-FROM-KEPT-FIX-REVIEW/review.md` (ledger `567267843`). No blocker.
Corrections (`b06c721ac`): each sentence for B1, m1–m3, n1 found in the advocates' notes or the rows (`cpuBusy` 0.4451 → 0.45).
§4 pushed 06:46:35 (activity log), first counted row 06:48:35; no harness or product change after it.
Rows: 135 a series, every round's order mulberry32(20261224 + round); every cell of §4.2, the spreads, ties, open's cost and `decodedPerStep` recomputed by an independent script (`recompute.py`) and matching. `c8` is `c-best.patch` byte for byte.
Minors (for the gathering row): m1 `toFrame0Ms` — by §4's own rule `c8` on the 192's gated cell (25 ms vs twice the spread, 33) is not refuted; direction holds (every `c8` cell later, 24–63 ms); "25–40 ms" is the gated cells'. m2 `design.md` "the same host" vs §4's "ran faster than §3's". m3 a cause labelled measured. n1 line doc row "owed its review".
Gate: `--quick` stops at the WASM client prerequisite (not built: nothing installed); comment budget passes.
Ready to merge: `claude/on-demand-from-kept`, `938c4f807` (into `claude/release-v0`; not merged here).
Plain words: the fix's numbers are what its raw rows say, and the small form of your idea was run exactly as its advocate wrote it, after the test was fixed in advance. One wording to soften: on the long series the later first picture is within the noise by the page's own rule, though it is later in every cell.
Owner: unchanged — whether on demand stays a choice beside nearby; if yes, c8 is the form to build.
