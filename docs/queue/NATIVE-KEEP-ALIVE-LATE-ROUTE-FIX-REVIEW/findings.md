# NATIVE-KEEP-ALIVE-LATE-ROUTE-FIX-REVIEW: findings

Blind review of PR 845's fix, `claude/native-keep-alive-late-route` `19ad38453..2448c66c7` (into
`claude/native-keep-alive-arm`), by a session that wrote none of it, 2026-12-25. Read against B1 of
`docs/queue/NATIVE-KEEP-ALIVE-LATE-ROUTE-REVIEW/findings.md`, the fix's brief and its plan.

## B1: closed

* **One origin for every arm.** `keep_alive_rows.py` adds `resume_from_lost_ms`: the first `last_byte` after the
  `change` row, timed from the run's netlink `del_addr`. Read here from every `rows.tsv` of both cells (a script of this
  session's, not the row's code): each run has exactly one `del_addr`; it is the first netlink row in time in 119 of 120
  runs; the 120th (12-24, a warm-up `new_link`) is why the brief's "first netlink row" became `del_addr`, and that is
  right. The first `del_route` follows `del_addr` by 0.01 ms (12-25) and 0.02–0.28 ms (12-24), so `del_addr` and the
  previous review's `del_route` are the same origin to the ms (*measured*). Rows are not time-sorted in the file, but the
  first `last_byte` after the change in file order is the earliest in all 120 runs.
* **The numbers recomputed from the rows** (12-25 netem cell, 20 runs each, *measured*): C0 243–279, C0-ka 241–277,
  E-err 243–278 ms, as the page says. E-err below C0-ka in 8 of 20, below C0 in 13 of 20, as the page says.
  `change` is 1.4–1.7 ms after Wi-Fi lost for C0 and C0-ka, 67.2–95.7 for E-err, as the *was* says. 12-24 cell: E-err
  below C0-ka in 14 of 20 on both origins, so `client-keep-alive.md` rightly stays unchanged.
* **The capture paragraph.** "reached the router" 109–134 ms, "left the client about 69–94 ms" (C0's runs less `cell`'s
  40 ms, *derived*), IP lengths, UDP payloads 41–44 and 30 (58 − 28): consistent. Pcaps not re-read here.
* **The code.** `keep_alive_rows_test.py` passes; each of five mutants redone here fails it: the first netlink row as
  origin, the first `del_route` as origin, the change as origin, `lstrip("-")` removed (the killed run), the resume 1 ms
  off. Both `runs.tsv` regenerate byte-identical; their first six columns are byte-identical to `19ad38453`'s.
  `emulated_rows_test.py` passes; comment budget ok.

## Nothing else changed

Seven files, all within the brief: the script and its test, the two `runs.tsv`, the netem page (table, method line,
predictions line, capture paragraph, each with its *was*), `native-migration.md` §5.3 (m1, 16 of 20 checked against
`client-keep-alive.md`'s "died in only 4 of 20"), the line doc. The verdict line is unchanged. The target branch is an
ancestor of the fix, so the merged tree is the fix's tree: the line doc is 12 287 B (limit 12 288).

## Not run here

The full gate (this container has no built WASM client; the steps the change touches were run by hand, above). No
minors.

ready to merge: claude/native-keep-alive-late-route, 2448c66c7
