state: done
started: 2026-12-25 23:36 UTC
heartbeat: 2026-12-25 23:39 UTC
by: zucgPhuu
outputs: docs/queue/LINK-TOTAL-COST-FIX-REVIEW/findings.md on claude/work-ledger; reviewed claude/link-total-cost 59ec723c4, PR 908

## Resume

2026-12-25 23:38 UTC: 2026-12-25 23:38 UTC: reviewing claude/link-total-cost at 59ec723c4; independent recompute of UI thread and renderer main from all 140 visits matches rows (0 diffs), M1 flags only run A 1-shared-d0; 10 tests pass, 8 mutants killed. Next: gate in /tmp/rv, scratch merge line-doc size, findings, done
2026-12-25 23:36 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/link-total-cost` at `59ec723c4` (PR 908): no blocker. Ready to merge: `claude/link-total-cost`, `59ec723c4` (not merged, as the row says). Findings: `docs/queue/LINK-TOTAL-COST-FIX-REVIEW/findings.md`.
B1 closed: an own script over every committed visit (140: three Android runs of 40, one iOS of 20) recomputes the UI thread and the renderer's main thread apart, matching `rows.jsonl` in all 140 and the verdicts and page tables. *Measured*, decode off: UI thread `port` 1.93–2.18 s a GiB, `shared` 2.48–2.62, `wt`/`ws` 0.06–0.07; renderer's main 0.37–0.44 in every arm.
M1: run 51829363867's `1-shared-d0` is the only visit of the 140 whose window starts with no app process sampled; it alone is the new miss.
m2 and tests: 10 of 10 pass; 8 mutants redone, all killed (the `later[-1]` end included). Nothing outside the brief changed; no simpler form seen.
m1 (minor, wording, no row): iOS's verdict gives the main threads as 0.0 where its sampler reads no threads; the page claims nothing for iOS.
Fixtures: one Android emulator (WebView 162), one iOS simulator; ratios between interleaved arms only, nothing on a phone.
Gate: stops at the prerequisites here (no WASM client); comment budget, line-doc size (6 824 B on a scratch merge into `claude/app-docs-gather`), check_links (no new unresolved) pass. CI did not run.
In plain words: the fix counts the app's main thread and the web view's main thread separately, and I checked its numbers against the raw samples myself: they agree everywhere. The port and the shared ring keep the app's main thread busy about a seventh to a sixth of the time during a fill; the page's own WebTransport barely touches it. The one visit thrown out is the only one that was measured before the app had started.
