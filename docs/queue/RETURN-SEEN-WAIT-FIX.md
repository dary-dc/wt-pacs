state: done
started: 2026-12-22 20:20 UTC
heartbeat: 2026-12-22 21:24 UTC
by: cb9a7F26
outputs: claude/return-seen-wait 941e0aac1, PR 663 (draft)

## Resume

2026-12-22 21:17 UTC: counted run in progress, 126 of 144 visits pushed at 37364aafd
2026-12-22 21:07 UTC: counted run in progress, 95 of 144 visits pushed at c4323924f; resume: FIRST=<next round> as above
2026-12-22 20:57 UTC: counted run in progress, 64 of 144 visits pushed at 714f2a610; resume: FIRST=<next round> as above
2026-12-22 20:47 UTC: counted run in progress, 32 of 144 visits pushed at 7a2cfe5b1; resume as the previous line
2026-12-22 20:37 UTC: §8 at b6a222e89+fix; smoke at 7561609f1. Counted run started 20:37: rounds 1-16 to rows/modes.jsonl; resume: count rows in modes.jsonl, rerun with FIRST=<next round> RUNS=<rest> (BASE=/tmp/rsw/base FIX=/tmp/rsw/fix DIR=/tmp/rsw/demo-series ARMS=N,N2,F CELLS=SCROLL,SIL30,RETURN); then modes.py, §9 results
2026-12-22 20:23 UTC: m1-m3 at f2e85bc74; §8 pre-registered at 142934590 (modes.py, FS arm). Next: setup (/tmp/rsw/base 524e57ed0, /tmp/rsw/fix 278ec340b, wasm pkg copied in, series-server, demo-series), smoke round 0 then ARMS=N,N2,F CELLS=SCROLL,SIL30,RETURN FIRST=1 RUNS=16 OUT=lab/return-seen-wait/rows/modes.jsonl
2026-12-22 20:21 UTC: m1-m3 corrected at f2e85bc74; next: write §8 pre-registration of the mode-count run, push, then build trees and run (README commands, ARMS=N,N2,F CELLS=SCROLL,SIL30,RETURN RUNS=16)
2026-12-22 20:20 UTC: claimed. Next: the brief.

## Result

Done 12-22 on `claude/return-seen-wait` 941e0aac1, PR 663 (draft, body updated). Page `docs/client/evidence/return-seen-wait.md`.
m1-m3 corrected in place (f2e85bc74): round 2's three old-run frames in 429 ms; paint 30 to 94; §6's SIL30 line labelled theory.
§8 pre-registered at b6a222e89 (SCROLL range fixed at 142934590) before round 0; rule and slow modes fixed from §6's rows; `modes.py`.
Run (M): 16 rounds, N/N2/F, SCROLL/SIL30/RETURN, 144 of 144 kept. Slow of 16: SCROLL 9/5/8, SIL30 8/5/8, RETURN 9/6/4.
Rule: RETURN below both controls but Fisher one-sided p 0.125 (bar 0.05); SIL30, SCROLL no rise -> not proposed. No stamped visits (F not above both controls).
§5's risk not seen; RETURN not bimodal on this (slower) container, so the 600 ms line cut F's own tail. design.md's paragraph moved: not proposed, open.
Fixtures: dbts_b1-q8-g8, one 20 Mbit/s 40 ms relay link, 4-core cloud container (browsers on 3, software AV1), headless Chromium; no phone.
Gate --quick stops at check_links.py on the three misses already on claude/release-v0; downloader tests and comment budget pass. Installed for the rig only: wasm-pack 0.15.0, meson (venv); decoder vendor fetched.
For the owner, plainly: the small change that makes old frames wait while you go back is still unproven. In a run twice as long, counting how often each case is slow, going back was slow 4 times in 16 with the change against 15 in 32 without, which leans the right way but could still be chance; and the change made nothing else slower (the earlier worry was noise). By the rule set before the run it is not proposed. Deciding it needs a slower host or a phone, or measuring the old frames' decode time during the return directly. The review row is next.
