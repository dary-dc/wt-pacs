state: started
started: 2026-12-10 14:36 UTC
heartbeat: 2026-12-10 14:50 UTC
by: H292svs8
outputs: (none yet)
## Resume
2026-12-10 14:36 UTC: claimed. Next: read QUEUE-LEAN-FIX-2-REVIEW B4 and its sketch, fix, test, mutate, replay, install docs/queue/due.py.
2026-12-10 14:50 UTC: the review's sketch (due-suggest.py) fails on today's ledger: §Queue files' new prose line names `docs/queue-2026-11-24.md` with no closing time, so it prints `check`, exit 1, on every firing. Fix: read list items only (any marker `*`, `-`, `+`, `N.`, `N)`, any indent), every queue file they name needs a closing time; prose is not a listing. Probes A-S and four mutants done in scratch (/tmp/claude-0/rv, probe.py); replay of 353 claims and 5 stall resumes since 12-06 running (one.sh, xargs -P8). Next: commit probe.py, probes.txt, replays under docs/queue/QUEUE-LEAN-FIX-3/, install docs/queue/due.py, page's script section and a rerun note in docs/design/queue-lean.md.
## Result
