state: done
started: 2026-12-28 03:07 UTC
heartbeat: 2026-12-28 03:25 UTC
by: edvcTXg2
outputs: review of PR 1075 (cc2adae14a): ready to merge; findings docs/queue/CLIENT-UNDER-ITS-KEY-BY-HAND-REVIEW/findings.md (ledger 6163bc3711); scratch arms claude/client-under-its-key-by-hand-review c919a9b330

## Plan

Decided by the brief: blind review of PR 1075's by-hand change (ca31055f5b..cc2adae14a) against its brief and plan; the fault on the old page and its absence on the new, by the proof's own cells (by-hand-keyed.yml, from f893d7743 and 8d8f81d40, viewer after each phase).
Rerun on a review branch of my own, `claude/client-under-its-key-by-hand-review` (from the proof branch, the workflow's trigger renamed, never merged), four arms pushed in a seeded order: fault (BY-HAND.md and README at ca31055f5b), fix (cc2adae14a's), mutant 1 redone (render's keyed sed removed), mutant 2 new (page's keep-client.sh run removed). Predicted: fix green in both cells; the other three red with the viewer or check failing after the update, passing after the way back.
Read: the diff line by line (render, page, check, back, undo), keep-client.sh against the host folder, the three earlier runs' conclusions, the evidence section and line doc; simpler form looked for; nothing outside the brief changed.
Ends "ready to merge: claude/client-under-its-key, cc2adae14a" or fix rows.

## Resume

2026-12-28 03:21 UTC: Fix 52214710411 green both cells; mutant-render 52214649748 and mutant-page 52214755724 red at the update's check, keyed viewer.js 404, both cells; rows pushed. Next: fault run 52214664855 (viewer 300 s timeouts), then findings and done
2026-12-28 03:21 UTC: Read done: diff, evidence, earlier raw rows agree; scratch merge onto release-v0 e621c675d2 line docs and comment budget ok; CI gate green on cc2adae14a. Waiting on runs 52214649748 52214664855 52214710411 52214755724. Next: their jobs and logs into docs/queue/CLIENT-UNDER-ITS-KEY-BY-HAND-REVIEW/, findings, result
2026-12-28 03:10 UTC: Four arms running on claude/client-under-its-key-by-hand-review (seed 20261228 order): mutant-render ae8d35a231 run 52214649748, fault a4d0e55c99 run 52214664855, fix c005bf7aba run 52214710411, mutant-page c919a9b330 run 52214755724. Next: read the diff and docs while they run; then each run's jobs (gh api repos/dary-dc/wt-pacs/actions/runs/<id>/jobs), artifacts into docs/queue/CLIENT-UNDER-ITS-KEY-BY-HAND-REVIEW/
2026-12-28 03:07 UTC: claimed. Next: the brief.

## Result

**Done, no blocker: ready to merge: claude/client-under-its-key, cc2adae14a (PR 1075, into claude/release-v0).** Findings and raw rows: `docs/queue/CLIENT-UNDER-ITS-KEY-BY-HAND-REVIEW/`.
1. *Measured*, the proof's own cells (by-hand-keyed.yml, from 8d8f81d40 and f893d7743) rerun on four arms in a seeded order: the old page shows the fault (run 52214664855: viewer "no result in 300 s" after the update and the update again, 3/3 after the way back, both cells); the fix is green (run 52214710411: viewer 3/3 exact after every phase, WT and WS, both cells).
2. Mutants: render's keyed alias removed, redone (run 52214649748), and a new one, page's keep-client.sh run removed (run 52214755724): both red at the update's check, keyed viewer.js 404, both cells.
3. Read: nothing outside the brief changed; no simpler form keeps the last build. Scratch merge onto release-v0 (e621c675d2): no conflict, line docs and comment budget ok. Local gate not run (no wasm-pack); CI green on cc2adae14a.
4. Minors, no fix row: m1 `back`'s touch creates an empty file if the kept folder is absent (`touch -c`); m2 the evidence's 4.2-4.4 s is one run's, the other gave up to 4.6 s.
Fixtures and limits: GitHub ubuntu-24.04 runners, Ubuntu's nginx 1.24.0, loopback, Chromium, images built on the runner, one run per arm; both old commits unkeyed, so a keyed-to-keyed update and the way back's touch are not run. The review branch `claude/client-under-its-key-by-hand-review` is scratch, not for merging; the client line doc's "review owed" sits on PR 1075's branch and was left alone.
For the owner: I checked, without having written it, the fix that lets a server set up by hand show the viewer after updating to the page that names its code by build. With the old instructions the viewer stayed blank after each update; with the new ones it opened every time, and two deliberately broken copies were both caught. Two small slips, nothing that blocks merging, which is your decision.
