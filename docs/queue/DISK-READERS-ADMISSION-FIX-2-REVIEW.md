state: done
started: 2026-12-26 11:32 UTC
heartbeat: 2026-12-26 11:34 UTC
by: pVaGY8NJ
outputs: docs/queue/DISK-READERS-ADMISSION-FIX-2-REVIEW/findings.md; ready to merge claude/disk-readers-admission-fix b3e2e8ab0; PR 980 not merged

## Plan

Decided: a blind read of PR 980 at b3e2e8ab0 against DISK-READERS-ADMISSION-FIX-REVIEW B1/B2 and the FIX-2 brief.
Checks, simplest first: (1) the diff b3e2e8ab0 against the reviewed tip, past the runners merge, touches only the 12-26
section of asked-frame-readers.md (and its one lines if numbers moved); (2) every s1 and s16 figure and every thread
range recomputed from both hosts' rows.tsv with threads.py and recompute.py, independently of the page's text;
(3) the runners merge clean and both sections read alike; (4) scratch merge onto claude/disk-readers, line-doc size
step, check_links. Blocker: a figure that does not recompute or sits on the wrong host. Minor: wording only.
Ends "ready to merge: claude/disk-readers-admission-fix, commit" or fix rows.

## Resume

2026-12-26 11:33 UTC: 11:45: every s1/s16 figure, thread range, A/A spread and the 16->64 fall recomputed from both rows.tsv (own script): all hold. Next: threads.py, scratch merge onto claude/disk-readers, line-doc size, check_links, findings, done.
2026-12-26 11:32 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge: `claude/disk-readers-admission-fix`, `b3e2e8ab0` (PR 980, draft into `claude/disk-readers`; not merged, §Merges).
Blind read against DISK-READERS-ADMISSION-FIX-REVIEW B1/B2: only the 12-26 section's numbers, verdict clause and owner's paragraph changed; the runners merge (`34d409d0e`) carried unchanged; ADR and line-doc one lines rightly untouched.
Every s1/s16 CPU figure, the s1 ring contrasts, the 16→64 fall (x64 −31 %, arm64 −39 %), every per-row thread range, its count above 4 and the pool A/A spread recomputed from both hosts' rows.tsv (168 rows each) with this review's recheck.py and threads.py: all match, each on its own host.
Scratch merge onto `claude/disk-readers` `ac7319f44` clean; line docs within 12 288 B (codecs.md at 12 288), comment budget ok, check_links 3 unresolved before and after. Full gate not run (container lacks the built WASM client; CI runs no gate into this branch).
Minors m1 (owner's "120–270" vs per-host peaks 151/270), m2 (the words-only push re-ran the branch's runner workflow) for the gathering row.
Findings: docs/queue/DISK-READERS-ADMISSION-FIX-2-REVIEW/findings.md.
For the owner, in plain words: the corrected page now puts each machine's numbers on the right machine and shows the thread bursts as they were; every number was rechecked from the raw rows and holds.
