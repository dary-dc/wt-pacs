state: done
started: 2026-12-16 13:23 UTC
heartbeat: 2026-12-16 13:28 UTC
by: b7ztkhEe
outputs: claude/statusline-context 9c9a22cc5, PR 551

## Resume

2026-12-16 13:28 UTC: 9c9a22cc5: 14 mutants each fail a test; start read timed (19.9 ms a refresh, under 50 ms); docs/queue/usage/statusline.md. Next: draft PR into claude/work-ledger, then done.
2026-12-16 13:25 UTC: ff1d78d65: statusline_usage.py shows ctx and cache, keeps start load and prompt_cache per session; usage_hook.py and week_report.py carry them; tests pass at repo root. Next: mutate each new test, time the start read on a 400k-token transcript, the status file's quotes, line doc, PR.
2026-12-16 13:24 UTC: 629c0737f: week_report.py and the usage tests brought from claude/worker-usage, all pass at repo root. Next: statusline_usage.py context and cache segments, per-session snapshot, usage_hook.py prompt_cache, week_report.py miss causes; tests mutated.
2026-12-16 13:23 UTC: claimed. Next: the brief.

## Result

Done: `claude/statusline-context` 9c9a22cc5, draft PR 551 into `claude/work-ledger`, not merged.
* `statusline_usage.py` prints `7d 11% · 5h 5% · ctx 142k/1M (start 20k) · cache warm 52m, 96%, 2 misses` from the reference's fields (quoted in `docs/queue/usage/statusline.md`); start load read once from the transcript's head, kept per session with `prompt_cache`.
* `usage_hook.py` puts that session's `prompt_cache` in its token record; `week_report.py` sums `miss_causes` and counts the records carrying them.
* Tests (fixtures: three hand-built transcripts, the two recorded ones of `usage_fixture/`; fields absent, `null` early, after a compaction): all pass; 14 mutants each fail one. Four test files and `week_report.py` came unchanged from `claude/worker-usage`.
* Measured (4-core cloud container, synthetic 1.8 MB transcript, last prompt 420 004 tokens, 30 interleaved rounds): a refresh median 19.9 ms reading the head, 19.6 ms kept; under the row's 50 ms, so the start load stays. A real 400k-token transcript was not timed.
* Not done here: a real local session's line and a record with cache figures; the status line does not run in cloud sessions. Commands: `docs/queue/usage/statusline.md` §The owner's local check.
* Full gate not run (it runs no `docs/queue/` test); comment budget and link check unchanged by these files.

For the owner: Claude Code already hands the status line the context size and the prompt cache's own counts, so the line
now shows how full the context is, how much of it the session started with, and whether the cache is warm, its hit
rate and its misses, at no model cost. The same cache counts are saved per session and land in the token record,
and the weekly report adds up why Claude Code says the cache missed. One limit: this only works in local sessions,
because cloud sessions never run the status line, so cloud workers' records will show no cache figures.
