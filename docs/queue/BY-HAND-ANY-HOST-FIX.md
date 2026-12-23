state: done
started: 2026-12-23 19:23 UTC
heartbeat: 2026-12-23 19:38 UTC
by: 5k2YX83z
outputs: claude/host-by-hand 3911c6233 (PR 758); claude/new-machine b6deb1d6c (PR 769); mutants claude/host-by-hand-fix-mutant-profile d304d3691, claude/new-machine-fix-mutant-profile cda5dfe2f

## Resume

2026-12-23 19:32 UTC: 20:20 new-machine 6c239ded5 run 51418781234 green x3 (profile stale/new/stale seen, as found); both mutants red at 'profile new' (51418477802, 51418819884); by-hand run 51418451056: 2 distro jobs failed in setup (443 in use at nginx restart), rerun-failed-jobs asked. Next: evidence sections, line doc, scratch merge size check
2026-12-23 19:27 UTC: 20:05 host-by-hand 6cd68d1ae (run 51418451056), new-machine 6c239ded5 (merge c10bbb0aa + fix) pushed; mutants claude/host-by-hand-fix-mutant-profile d304d3691 (run 51418477802), claude/new-machine-fix-mutant-profile pushed. Next: read the four runs; evidence sections in server-alone.md and new-machine.md; line doc; scratch merge onto release-v0 for the line-doc size step
2026-12-23 19:25 UTC: 19:50 host-by-hand 6cd68d1ae pushed (fix + proof marks profile), run 51418451056; mutant claude/host-by-hand-fix-mutant-profile d304d3691 run 51418477802 (must fail at 'profile new'). Next: merge host-by-hand into claude/new-machine, same fix + apt blocks + m1-m3 in NEW-MACHINE.md
2026-12-23 19:24 UTC: 19:35 read brief and findings; doing BY-HAND.md on claude/host-by-hand first: NEW's profile fetched in update, health flags, proof shows NEW's profile used (a stale-marked profile written before the first update), then merge into claude/new-machine and NEW-MACHINE.md
2026-12-23 19:23 UTC: claimed. Next: the brief.

## Result

Done. M1: both pages' update now fetches NEW's io_uring profile before the new server starts (one line each); the way back needs nothing, now measured: the old container keeps the profile it was created with.
claude/host-by-hand 3911c6233 (PR 758; fix 6cd68d1ae): proof run 51418451056 green on all four runners (attempt 2; attempt 1 lost two jobs to the known 443-in-use setup flake). claude/new-machine b6deb1d6c (PR 769; host-by-hand merged twice, fix 6c239ded5): run 51418781234 green x3, rerun on bb146dfb7 green; tip runs (docs only) were in progress at the end.
Proof (both): before the first update the profile on disk is marked (defaultErrnoRet 38, a stand-in: OLD and NEW serve the same file) and the server recreated under it; after the update it holds NEW's, after the way back the marked one (docker inspect). Mutants (the line removed): claude/host-by-hand-fix-mutant-profile run 51418477802 and claude/new-machine-fix-mutant-profile run 51418819884, both red at the first 'profile new'.
m1: --health-timeout 2s --health-retries 15 in both pages. m2: Ubuntu 24.04 named. m3: the undo's claim narrowed to what the snapshot compares; /etc/group and systemd named as not compared.
The coordinator's apt finding: NEW-MACHINE.md step 1's install is a block alone with the warning and NEEDRESTART_SUSPEND=1, the undo's purge one command; BY-HAND.md has no apt command. The page says the proof runs blocks as a script and cannot see it.
Evidence: server-alone.md and new-machine.md §The update's io_uring profile; raw rows docs/queue/BY-HAND-ANY-HOST-FIX/ on claude/work-ledger. Scratch merges onto claude/deploy-from-zero and claude/release-v0: clean, line docs within 12 288 bytes (release.md exactly 12 288 on host-by-hand), comment budget ok; full gate not run here (no WASM client build in this container).
Limits: GitHub's Ubuntu 24.04 runners, loopback; the marked profile differs from NEW's by the mark, not by a call the server needs.
For the owner: when you update either page's install, the new server now runs under the new commit's security profile, as the usual deploy does; before, it kept the first one forever. Undoing an update still restores the old server exactly as it ran.
