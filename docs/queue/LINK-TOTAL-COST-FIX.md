state: done
started: 2026-12-25 21:54 UTC
heartbeat: 2026-12-25 21:59 UTC
by: 2XbsnAcn
outputs: claude/link-total-cost, 59ec723c4, PR 908

## Resume

2026-12-25 21:58 UTC: 59ec723c4 page and lines doc corrected. Next: LINK-CARRIER-OFF-MAIN brief's quoted numbers on the ledger (already the review's amended line; check), scratch-merge line-doc size, gate, result
2026-12-25 21:56 UTC: 2bdd4b04c rows/verdicts recommitted from the rerun. Next: link-total-cost.md tables' main-thread column split, P3, Verdict, Defects, plain words, run A shared d0 (4 visits); lines/app.md; LINK-CARRIER-OFF-MAIN brief's numbers on the ledger
2026-12-25 21:56 UTC: 6d7af16c4 read.py split UI/renderer, M1 miss, m2 test (10 pass, 6 mutants killed); M1 hits only run A 1-shared-d0, so a read.py miss, no android.sh change. Next: rerun read.py on the 4 committed runs (series from artifact 17872495700), recommit rows/verdicts, then fix link-total-cost.md, lines/app.md, brief's numbers
2026-12-25 21:54 UTC: claimed. Next: the brief.

## Result

Done on `claude/link-total-cost` (PR 908, draft into `claude/app-docs-gather`), commits 6d7af16c4, 2bdd4b04c, 59ec723c4; no new run.
B1: `read.py` gives the app's UI thread (the app's thread whose tid is its pid) and the renderers' `CrRendererMain` apart, per visit and a GiB in the verdict (`ui_thread_s`, `renderer_main_s`), not their sum.
M1: a visit whose fills' window starts at a sample without the app is a miss by name (`window_starts_without_app`). Over the four committed runs it hits one visit only, run 51829363867's first (`1-shared-d0`), so no visit added to `android.sh`.
m2: the window test has two samples after the last frame (the `later[-1]` mutant is now killed). 10 of 10 tests pass, 6 mutants killed.
Rerun of `read.py` on every committed visit; rows and verdicts recommitted. *Measured*, decode off, median of 5: UI thread `port` 1.93–2.18 s a GiB, `shared` 2.48–2.62, `wt`/`ws` 0.06–0.07; renderer's main 0.37–0.44 in every arm. `shared` run A becomes 1.15 (1.14–1.17) on 4 visits, from 1.17 (1.14–1.54).
Corrected in place: `link-total-cost.md` (What is read, both tables, P3, P4, Verdict, Defects, plain words), `docs/lines/app.md`, LINK-CARRIER-OFF-MAIN's brief.
Fixtures: one Android emulator and one iOS simulator; ratios only, nothing on a phone.
Gate: stops at the prerequisites (no WASM client, no wasm-pack here); read_test, comment budget, line-doc size on a scratch merge (6 824 B), check_links (none new) pass. CI did not run.
In plain words: we had been adding two different threads' work together and calling it the app's main thread. Counted apart, the port and the shared ring keep the app's main thread busy about a seventh to a sixth of the time while frames flow, not a sixth to a fifth. The page's own WebTransport keeps it almost idle. Nothing about which link is leanest changes.
