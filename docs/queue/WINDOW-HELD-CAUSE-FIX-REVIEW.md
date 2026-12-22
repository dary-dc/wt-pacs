state: done
started: 2026-12-22 22:00 UTC
heartbeat: 2026-12-22 22:02 UTC
by: x1dppT9w
outputs: claude/work-ledger a2106b728: docs/queue/WINDOW-HELD-CAUSE-FIX-REVIEW/findings.md; ready to merge claude/window-held-cause 4b82eb978 (PR 655)

## Resume

2026-12-22 22:01 UTC: B1, B2, m1-m4 checked against rows at 4b82eb978 (summary reproduces, segments = review's nearest, mutant brings back -72 ms). Next: gate --quick, findings, done.
2026-12-22 22:01 UTC: B1 checked: summary reproduces from rows at 4b82eb978 (order only), segments equal review's nearest script. Next: page diff against B2, m1-m4; scope; gate --quick.
2026-12-22 22:00 UTC: claimed. Next: the brief.

## Result

Done, no blocker. **Ready to merge: `claude/window-held-cause`, `4b82eb978`** (PR 655, draft; after PR 651; the line doc's
conflict with `claude/release-v0` resolved at merge). Findings: `docs/queue/WINDOW-HELD-CAUSE-FIX-REVIEW/findings.md`.
B1 closed: the summary reruns from the rows line for line; all 18 visits' segments equal the first review's nearest-row
script; restoring the first-row match brings back the −72 ms wire segment (mutant killed); single-row asks sit within
−0.81..+0.63 ms of their offset (derived). B2 closed: the 20M far ask's extra wait is split into admit +390 ms (W's
~1.3 MB window smaller than the 2.15 MB frame) and wire +485 ms (fill bytes beside it), the bounded variant's effect
labelled theory. m1–m4 closed, every new number recomputed. n1 (design.md T3 changed, as CLAUDE.md requires), n2 (a
theory clause resting on round 1 only) need no row. Fixtures: the page's three cause forms, 3 rounds an arm, one cloud
container; no new run. Gate: `--quick` stops at prerequisites here (no `wasm-pack`), no CI on that commit; lab and docs only.
In plain words: the corrected page now matches its own rows and says honestly that a third of the slower far jump comes
from the lighter memory setting holding less than one picture on a slow lossy link; the decision (keep the default
memory, no rerun yet) is unchanged and nothing in the server changes.
