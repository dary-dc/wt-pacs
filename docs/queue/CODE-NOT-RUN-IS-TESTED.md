state: started
started: 2026-12-25 13:19 UTC
heartbeat: 2026-12-25 13:46 UTC
by: UYvYqZzq
outputs: claude/code-not-run-is-tested, 8fc21da34, PR 876

## Plan

Decided by the brief: the blocks a reader can meet (a lost link, a bad file, a refused session, a slow disk) that no
reader's run reached, each either reached by a test or given a reason it cannot be.
1. Server: `cargo test` of `series-server` and `common/` (default features) built with `-C instrument-coverage`, as
   PR 858's server rows were; `llvm-cov export` gives the lines no test reaches. Out of scope by the brief: lab arms
   and second ways behind flags nothing sets (PR 858's 322 lines), the bundle writer, the 8 dead lines.
2. Page: the client's node tests and the gate's browser checks under `lab/coverage/browser-coverage.cjs` (PR 858's
   tool); visit 1 already is `run_check.sh`, so its unrun functions are the page's list; keep the reader-met ones.
3. Each remaining block, read: the smallest test through an existing lever (the store's `force_pool_reads`/levers,
   the transport's test hooks, a crafted file, a dropped connection) or a reason, then a line in
   `docs/queue/what-stays-list.md`. No new lever in the product. Each new test mutated (break the code, see it fail).
4. Page `docs/what-the-product-runs.md` section or its own evidence file on `claude/code-not-run-is-tested`
   (from `claude/release-v0`, with PR 858's branch merged for its tools), raw rows committed; gate; draft PR.
Options, simplest first: tests only where an existing lever reaches the block; else a reason. Checked by mutation and a
second coverage run with the new tests.

## Resume

2026-12-25 13:46 UTC: 13:46: (the times in the Resume lines before this one were mis-stated; the heartbeats are right) PR 876 at 8fc21da34; what-stays §G and fix row PAGE-FAILURES-SHOWN pushed. Next: done.
2026-12-25 13:45 UTC: 16:15: PR 876 draft into claude/release-v0 at 8fc21da34. Next: what-stays §G, fix rows, gate log, done.
2026-12-25 13:42 UTC: 15:55: page docs/what-the-tests-reach.md and raw rows written (uncommitted, pushing now). Next: what-stays §G, fix row PAGE-FAILURES-SHOWN(+REVIEW), line doc, gate, draft PR, done.
2026-12-25 13:40 UTC: 15:35: 0ac3e8f5c pushed (a page test: decoders never up). Raw rows classed in docs/what-the-tests-reach/ (uncommitted). Next: the page docs/what-the-tests-reach.md, what-stays lines, a fix row for the page's failure displays, line doc, gate, draft PR.
2026-12-25 13:31 UTC: 14:45: page: of 198 functions the gate's page check never ran (PR 858 page-check.json), the gate's node tests under NODE_V8_COVERAGE reach 97; 71 are reached by no test and no visit. Next: read the 71, tests for the reader-met ones, then the page.
2026-12-25 13:29 UTC: 14:20: abc828a68 pushed: 6 server tests (5 lines newly reached, mutated: 7 killed, 2 equivalent survivors). Residual 90 server lines classified in scratch. Next: page's unrun functions from PR 858 page-check.json + node tests under V8 coverage; then the page and what-stays lines.
2026-12-25 13:24 UTC: 13:50: server tests under coverage: 1939 of 2121 lines (lcov DA, tests cut) run; 182 unrun, ~60 outside lab arms. Next: tests A truncated bundle, B EIO open, C failed read-ahead, D link lost mid-frame, E ws ping; then page.
2026-12-25 13:19 UTC: claimed. Next: the brief.

## Result
