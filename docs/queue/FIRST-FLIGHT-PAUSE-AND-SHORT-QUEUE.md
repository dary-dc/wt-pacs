state: done
started: 2026-12-27 03:05 UTC
heartbeat: 2026-12-27 03:42 UTC
by: nyRgXGz5
outputs: claude/first-flight-pause-short-queue 2af1a74c7, PR 1054; claude/work-ledger docs/queue/FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE/page.md

## Resume

2026-12-27 03:41 UTC: draft PR 1054; tip c83820f9a; gate --quick stopped at prerequisites (WASM client not built); building the clients, then gate again
2026-12-27 03:41 UTC: branch tip 00c1c3d48; gate running (scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE/gate.log); next: draft PR into claude/first-picture-under-cubic-restart, done
2026-12-27 03:40 UTC: page 20b29fa36 pushed (240 000 loses nowhere); RELAY-BYTES-BALANCE appended; next: README and line doc on the branch, size check, draft PR into claude/first-picture-under-cubic-restart, done
2026-12-27 03:37 UTC: q32 rows pushed 0d51fa23e; next: the drop-log diagnostic (lab/release-whole/diag.mjs, uncommitted) then page.md
2026-12-27 03:30 UTC: q10 rows pushed a89eaf935; q32 running (bash /tmp/rnw/runs.sh q32, resumable); next: a drop-log diagnostic of the ~1855 overflowed packets every cubic arm shows at q10 and q50 alike, then page.md
2026-12-27 03:23 UTC: q50 done c1d2342c1 (P1, P2 held); q10 running round 2 of 5, then q32 (bash /tmp/rnw/runs.sh q10|q32, resumable)
2026-12-27 03:18 UTC: q50 rows pushed c1d2342c1b; next: bash /tmp/rnw/runs.sh q10 then q32 (resumable: run.mjs skips visits already in OUT)
2026-12-27 03:09 UTC: protocol 0091547fc pushed before any counted row; harness 31ca6dde4 on claude/first-flight-pause-short-queue; next: run q50 pause,restart then q10, q32 (lab/release-whole/run.mjs, builds in /tmp/rnw: edf816bd5 tree, target-next, series)
2026-12-27 03:05 UTC: claimed. Next: the brief.

## Result

Done. Page `docs/queue/FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE/page.md`; protocol `0091547fc` pushed 03:09:15, first counted row 03:09:33.
Rows on `claude/first-flight-pause-short-queue` (`c1d2342c1` q50 pause and restart, `a89eaf935` q10, `0d51fa23e` q32; tip `2af1a74c7`), draft PR 1054 into `claude/first-picture-under-cubic-restart`.
Measured, cellular relay, 4 arms, 160 visits, 2 void: `iw240k` loses in no cell, nor does `iw38k`. First picture −182 to −231 ms against `iw12k` at every depth (10, 32, 50 packets); ask after a 15 s pause ties (−2 to −8 ms); refill after a server restart −197 ms (under the 10 % bar). Every frame exact.
Read from the source: `cubic-restart` does not restart slow start after an idle spell (`restart.rs` `on_sent`); the brief's expected re-burst does not happen. P1–P3 held; P4 refuted in the arm's favour.
Correction, in place on the parent page: this harness's relay queue was always 50 packets (`link_impair.py`'s default binds before `--queue-ms`), not 1.29 MB.
`bbr` loses the ask after a pause behind 10 and 32 packets (+79, +62 ms, 5 of 5).
Found: ~1 850 packets overflowed per fresh connection in every `cubic-restart` arm (slow start overrunning the link, same at every depth and window), yet delivered bytes are 1.02 × needed: the counts do not balance. RELAY-BYTES-BALANCE and its review appended.
Gate: `--quick` stopped at prerequisites (no WASM client; the container has no wasm-pack or wasm32 target and a worker installs none); `check_links.py` and the comment budget pass; CI did not run (the PR is not into `claude/release-v0`). Line doc trimmed to 12 276 bytes on the merged tree.
Scope: one 4-core cloud container, headless Chromium, software WebGL, a userspace relay; one synthetic 0.97 MB-a-frame series; no phone, no Wi-Fi run.
For the owner, in plain words: the cases where a bigger start could hurt were tried (a 15 s pause then a far frame, a server restart, a link buffer of 10 or 32 packets). The 240 000-byte start lost in none; the first picture stays about a fifth of a second sooner on this cellular-like link. Cloud-machine times, not a phone's.
Owner decision: make 240 000 B the initial window under `cubic-restart`?
