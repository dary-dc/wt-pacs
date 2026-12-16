# STATUSLINE-CONTEXT-REVIEW: findings

PR 551, `claude/statusline-context` 9c9a22cc5, read against the STATUSLINE-CONTEXT brief in
`docs/queue-usage-2026-12-16.md` (its plan is the brief's *Decided / Options / Rules out / Check*). Merged into
`claude/work-ledger` `--no-ff` at `f251e489e`.

**Verdict: no blocker.**

## What was checked, and how

* **The reference.** Fetched https://code.claude.com/docs/en/statusline again (12-16 13:40 UTC) and compared it with
  the quotes in `docs/queue/usage/statusline.md`: every quoted row matches the page word for word. The fields the code
  reads (`context_window.total_input_tokens`, `context_window_size`, `prompt_cache.warm`, `expires_at` in epoch seconds,
  `hit_ratio`, `misses`, `miss_causes`) are all named there; nothing outside the reference is read. The brief's
  *Rules out* (no per-category context breakdown) holds.
* **Tests** (measured): every `docs/queue/*_test.py` passes on the branch and on the merged tree, run from the
  repository root: statusline 6, usage_hook 4, usage 4, week_report 6, ledger 12, host 14.
* **Mutants** (measured, my own set, not the author's): 15 mutants of `statusline_usage.py`, `usage_hook.py` and
  `week_report.py`'s new lines (the sidechain and synthetic filters, the kept start load, the cache-write term, the
  `/size`, the plural, the write condition, the snapshot's `prompt_cache`, `if not total`, the atomic replace, the
  hook's field and session id, the report's count and sum). 14 fail a test; one survives (m6).
* **The 50 ms bound** (measured, re-run): 4-core cloud container, a synthetic 1.37 MB transcript of 400 requests,
  30 rounds, kept and re-read interleaved: a refresh median 19.6 ms (p90 21.2) re-reading the head, 19.5 ms (p90 21.9)
  kept. Agrees with the author's 19.9 / 19.6 ms. A real 400 000-token transcript was not timed here either; the read
  stops at the first main request, so its size does not enter (theory, from the code).
* **Repo steps on the merge and its first parent:** comment budget and personal paths fail identically (pre-existing);
  links 1572 unresolved against 1571 (m5). Full gate not run: client prerequisites (wasm package, decoder) absent here,
  and no server or client file is in the diff.
* **Not checkable here:** a real local session's line and a record carrying the cache figures (the status line does
  not run in a cloud session); `docs/queue/usage/statusline.md` §The owner's local check holds the commands.

## Minor (none blocks)

* **m1** (shown): `start_load` stops the status line with a traceback, so the line goes blank, on a transcript line that
  is JSON but not an object, or on `"model": null` (`AttributeError` is not caught). Claude Code is not known to write
  either; `usage.py` shares the pattern. Catching `AttributeError` beside `OSError, TypeError` closes it.
* **m2** (theory): `usage.py` takes the first main request by timestamp, the status line by file order. They agree on
  every fixture; they would differ only on a transcript written out of time order.
* **m3** (theory, not measured): the Stop hook may read the session snapshot before the status line has refreshed for
  the turn's last response, so a record's `prompt_cache` can lag one response. The owner's local check would show it
  (compare the record with the snapshot after a few more seconds).
* **m4** (shown, pre-existing, from `claude/worker-usage`): `week_report_test.py`'s baseline test passes only from the
  repository root: `week_report.py`'s `git log -- docs/queue-*.md` pathspecs resolve against the working directory, so
  from `docs/queue/` the commit count is empty and the test fails. A `:/` prefix on the pathspecs fixes it.
* **m5** (shown): `statusline.md` quotes the reference's relative anchors `#prompt-cache-fields` and `#last-miss-cause`,
  which do not resolve here (the link check's +1); the page's absolute URLs would.
* **m6** (shown): the cache's minutes survive `round` → `int` (the test's 52 m 20 s rounds the same both ways). A nit.

**Coordination note.** `week_report.py`, its test and the usage tests now sit on `claude/work-ledger` with this row's
change; a later merge of `claude/worker-usage` here will conflict on `week_report.py` and `week_report_test.py`
(this side is the superset).

Fixtures and their limits: the author's three hand-built transcripts and the two recorded ones in `usage_fixture/`;
my timing transcript is synthetic and smaller on disk than a real 400 000-token one.
