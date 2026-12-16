# The status line: plan, context and cache

`docs/queue/statusline_usage.py`, the repository's `statusLine` (`.claude/settings.json`), prints one line from the input
Claude Code hands it, with no model call:

```
7d 11% · 5h 5% · ctx 142k/1M (start 20k) · cache warm 52m, 96%, 2 misses
```

| part | from | shown when |
| --- | --- | --- |
| `7d`, `5h` | `rate_limits.seven_day` / `five_hour.used_percentage` | a plan with limits; else `plan limits: n/a` |
| `ctx 142k/1M` | `context_window.total_input_tokens` / `context_window_size` | after the first response (`0` before it) |
| `(start 20k)` | the transcript's first main-conversation request: input, cache reads and cache writes, as `usage.py`'s `start_load` | once that request is in the transcript |
| `cache warm 52m, 96%, 2 misses` | `prompt_cache`: `warm` and minutes to `expires_at`, `hit_ratio`, `misses` | after the main conversation's first response |

**What it leaves.** The plan's reading in `$CLAUDE_USAGE_SNAPSHOT` (default `/tmp/claude-usage-snapshot.json`), as
before; the session's in the same name with `-<session_id>` before `.json`: `start_load` and `prompt_cache` whole. Per
session, because one machine runs several sessions at once (`docs/design/worker-usage.md` N3 on `claude/worker-usage`)
and a cache belongs to one. `usage_hook.py` copies that `prompt_cache` into the session's token record;
`week_report.py` sums its `miss_causes` beside `usage.py`'s own misses.

**Kept, not re-read.** The start load is read once, from the transcript's head, and kept in the session's file.
Measured 12-16 on a cloud container (4 cores), a synthetic 1.8 MB transcript of 400 requests whose last prompt is
420 004 tokens, 30 rounds interleaved: one refresh, the Python process included, median 19.9 ms (p90 25.1) reading
the head, 19.6 ms (p90 22.1) with the start load kept; parsing the whole transcript, in process, 3.8 ms (p90 4.9).
Every figure is under the 50 ms the row allowed, so the start load stays in the line. Not measured: a real
400 000-token transcript, larger on disk than the synthetic one; reading only the head keeps its cost
independent of the size.

**Where it runs.** Local sessions only: the status line does not run in a cloud session (N1, checked 12-15), so cloud
workers' records carry `prompt_cache: null` and the report counts them out ("N of M records carry the cache figures").

## The reference, quoted

From https://code.claude.com/docs/en/statusline, read 2026-12-16 (Claude Code 2.1.348 in the cloud container):

> | `context_window.total_input_tokens`, `context_window.total_output_tokens` | Token counts currently in the context window, from the most recent API response. Input includes cache reads and writes |
> | `context_window.context_window_size` | Maximum context window size in tokens |

> | `prompt_cache` | The session's [prompt cache](https://code.claude.com/docs/en/prompt-caching.md) statistics for the main conversation: hit ratio, misses, and whether the cache is warm. See [prompt cache fields](#prompt-cache-fields) for every field. Absent until the main conversation's first API response. Requires Claude Code v2.1.251 or later |

> * **Combined totals** (`total_input_tokens`, `total_output_tokens`): tokens currently in the context window. `total_input_tokens` is the sum of `input_tokens`, `cache_creation_input_tokens`, and `cache_read_input_tokens`; `total_output_tokens` is the output tokens from the most recent response. Both are `0` before the first API response.

> * `context_window.used_percentage`, `context_window.remaining_percentage`: may be `null` early in the session

> | `warm` | Whether the cached prefix is still within its TTL. `false` when the last response reported no cache tokens, even while `caching_observed` is `true` |
> | `ttl` | [Cache lifetime](https://code.claude.com/docs/en/prompt-caching.md#cache-lifetime) of the current cached prefix: `"5m"` or `"1h"` |
> | `expires_at` | When the cached prefix leaves its TTL and goes cold, in epoch seconds. `null` when the last response reported no cache tokens |
> | `misses` | Requests that re-processed content the cache already held: more than 5% and at least 2,000 tokens of what the request could have read from cache, with no compaction or tool-result clearing to explain the shortfall in cache reads |
> | `hit_ratio` | Cache read tokens as a fraction of all input tokens this session, from 0 to 1. The denominator counts cache reads, cache writes, and uncached input. `null` while those counts are all zero |
> | `last_miss_cause` | What Claude Code identified as the likely cause of the last miss, described under [Last miss cause](#last-miss-cause). Requires Claude Code v2.1.260 or later |
> | `miss_causes` | How many of this session's diagnosed misses had each cause, keyed by the same cause names as `last_miss_cause`. Requires Claude Code v2.1.260 or later |

> The object appears after the main conversation's first API response. Claude Code doesn't count subagent requests in these statistics.

`ttl` and `last_miss_cause` ride in the snapshot and the record; the line shows neither.

## The owner's local check (not run: no status line in a cloud session)

In a local checkout, with this branch's scripts:

```bash
git fetch origin claude/statusline-context
export USAGE_SCRIPTS_REF=origin/claude/statusline-context USAGE_BRANCH=claude/usage-test
claude    # work a few turns; the line shows ctx and cache after the first answer; /compact once, then one more turn
ls /tmp/claude-usage-snapshot-*.json && python3 -m json.tool /tmp/claude-usage-snapshot-*.json | head -20
git fetch origin claude/usage-test && git show origin/claude/usage-test --stat | head   # after the session ends: its record
```

The record's `prompt_cache` should match the snapshot's.
