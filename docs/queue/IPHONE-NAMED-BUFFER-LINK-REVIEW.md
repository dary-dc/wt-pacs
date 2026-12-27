state: done
started: 2026-12-27 22:06 UTC
heartbeat: 2026-12-27 22:45 UTC
by: a6unWozH
outputs: claude/iphone-named-buffer-link-review 23b7794f2 (rerun 52178820880); fix rows appended

## Plan

Decided: whether PR 1080 (`claude/iphone-named-buffer-link` at 107474ddc) is ready to merge into `claude/app-docs-gather`.
Blind (this session wrote none of it). Measurement: protocol page pushed before counted run 52171714477; the rows are
what the page says; every table figure recomputed from `rows.jsonl` by a script of this row's own; claims inside the
fixtures; any arm below its best. Code: what carried each arm's bytes read from the shell's counters in every row; the
slow page (full ring) and the mutant rerun in CI on a review branch of its own (`claude/iphone-named-buffer-link-review`,
a new workflow, push-triggered, contents: read), on both buffer forms, since the verdict's form (each slot its own buffer)
had neither; nothing outside the brief changed; the simpler form looked for. Ends "ready to merge: branch, commit" or
fix rows.

## Resume

2026-12-27 22:35 UTC: rerun 52178820880 in its visits; next: read it, findings, fix rows
2026-12-27 22:10 UTC: read done: table recomputed from rows (all figures match), page pushed 19:58 before run 52171714477 at 21:08; found B1 (--link auto takes the one-buffer form the verdict rejects); waiting rerun 52178820880; next: read it, findings, fix rows
2026-12-27 22:08 UTC: rerun 52178820880 at 253512cf8 on claude/iphone-named-buffer-link-review going (1 round, slow+mutant on both forms); next: recompute the table from rows.jsonl, read the run when done
2026-12-27 22:06 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge. There are two blockers, and IPHONE-NAMED-BUFFER-LINK-FIX and its review are appended. The findings are in `docs/queue/IPHONE-NAMED-BUFFER-LINK-REVIEW/findings.md`.
Reviewed: `claude/iphone-named-buffer-link` 107474ddc (PR 1080). Rerun 52178820880 ran on `claude/iphone-named-buffer-link-review` (rows at 2fe7aa44a; tip 23b7794f2): iOS 27.2 simulator, one round, behaviour and ratios within the job.
Holds: the page was pushed before the counted run. Every figure was recomputed from the rows by a script of this row's own. In every row, each arm's bytes are on its own carrier only. Full ring on buffer-slots: exact, 1173 waits, 0 overwrites. The mutant was redone on both forms: overwrites counted (22, 12), no frame received, so the check fails.
B1: `--link auto` on iOS 27 reads the whole ring as one buffer (`Shell.swift` sets PER_SLOT only for buffer-slots). That is the form the verdict rejects (1.6 to 1.9 × the scheme).
B2: Q4 was not reproduced. Buffer-slots ÷ scheme on the main thread is 1.32 in the rerun, against 0.92 and 0.89 in the counted run, so "no more than the scheme" is not shown.
Minors m1 to m4: the setup run that met the page's counted-run rule; ws shown by absence only; the one-buffer slow page stalled at 18 of 56 after 8 redials in the rerun; Q3 fails by a broken stream, not a digest.
Gate: comment budget ok; links show the same 3 unresolved as the base; the line doc is within size on a scratch merge. The local gate cannot run (no WASM client) and CI's gate did not run.
For the owner: the new iPhone link works and is safe. The app waits when the page is slow, and a deliberately broken app is caught. Whether it costs the page less than today's link is not settled: one more run showed it about a third dearer. The app's own pick also chose the slower way to read. Both are queued to fix and measure again.
