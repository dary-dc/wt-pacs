state: started
started: 2026-12-06 14:41 UTC
heartbeat: 2026-12-06 14:45 UTC
by: 1YkT9rP8
outputs: findings in PR 489's body (pending)
## Resume
Done so far: plan test green at dcb582667; 6 plan mutants re-run, all killed (null filter dropped, firstRep inverted, missing check dropped, fewest the most, window start edge dropped, firstRep over every repetition). Found B3: in a split row with no common window only the view's half is dropped; HTJ2K's frames (decoded while the view drew nothing) still enter the HTJ2K together median, and `fewest` reads 0 beside windowed rows (probe: rows apart + 100 ms + 50 ms -> together htj2k 100 fps from [0.4375, 10, 10] ms, fewest 0). README and FIX-2 both say such a row counts in no rate. Running: 20x `round_headless.sh --static` (needs `pip install meson` and `-r ingest/requirements.txt`, `ingest/tools.sh`), rows to dry-20.txt here. Next: findings to PR 489's body (with FIX-2's §Fix 2 from pr-489-fix-2.md, which FIX-2 could not post), append MIDDLE-PHONE-BENCH-FIX-3 and its -REVIEW rows.
