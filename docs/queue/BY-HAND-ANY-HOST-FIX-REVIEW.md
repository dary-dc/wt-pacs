state: done
started: 2026-12-23 19:40 UTC
heartbeat: 2026-12-23 19:45 UTC
by: LC1cKHMT
outputs: review of claude/host-by-hand 3911c6233 (PR 758), claude/new-machine b6deb1d6c (PR 769); mutants claude/host-by-hand-fix-review-mutant-order 662675060, claude/new-machine-fix-review-mutant-order 3fce9ae68

## Resume

2026-12-23 19:42 UTC: 19:50 runs read: 3911c6233 run 51420785018 in progress (4a2fefae3's run lost one job to the 443 setup flake); b6deb1d6c 51420809773 green x3, profile new/stale passed on every runner; both fix mutants red at 'profile new'. Own mutants pushed: claude/host-by-hand-fix-review-mutant-order, claude/new-machine-fix-review-mutant-order (curl after the new server starts). Next: read their runs, scratch merges.
2026-12-23 19:41 UTC: Plan: (1) diffs from reviewed tips 200ed05dc / 0db2ceb9c touch only pages, proofs, evidence, line doc; (2) curl line before the new server in both updates; (3) proof runs on both tips: profile new/stale on every runner; (4) mutant redone (line cut, script changes, mutant runs red at profile new); (5) m1-m3 and apt block; (6) scratch merge onto release-v0, line-doc size, comment budget. Diffs read: (1),(2),(5) as claimed. Next: CI runs.
2026-12-23 19:40 UTC: claimed. Next: the brief.

## Result

Done. Blind review of BY-HAND-ANY-HOST-FIX: no blocker; M1, m1 to m3 and the apt finding closed as the brief asks; nothing else changed (diffs from the reviewed tips 200ed05dc and 0db2ceb9c: the two pages, their proof workflows, the two evidence pages, docs/lines/release.md).
The line: both update blocks fetch NEW's seccomp-uring.json before the new server starts; the way back is unchanged. Proof runs read: claude/host-by-hand 3911c6233 run 51420785018 green on all 4 runners (6cd68d1ae run 51418451056 attempt 2 the same); claude/new-machine b6deb1d6c run 51420809773 green on all 3. Every job passed 'profile new' after the update and 'profile stale' after the way back (docker inspect); downtime and before/after rows recomputed from the raw rows as the evidence pages give them (4.2 s; 6.6 to 8.7 s).
Mutants: the fix's own (line removed, runs 51418477802, 51418819884) read red at the first 'profile new'. Redone here with another cut, the line moved after the new server starts: claude/host-by-hand-fix-review-mutant-order run 51421903020 and claude/new-machine-fix-review-mutant-order run 51421911181, both red at 'profile new' with the curl seen to run (one x86-64 runner each).
m1 to m3 in place (health timeout 2s, retries 15 on both pages; Ubuntu 24.04 named; the undo's claim narrowed, /etc/group and systemd named as not compared). Step 1's install is a block alone with the warning and NEEDRESTART_SUSPEND=1; the purge one command; the page says the proof cannot see a pasted install. BY-HAND.md has no apt command.
Minor m1 (line-doc size, gathered at the end, no fix row): PR 758 merged alone onto claude/release-v0 f893d7743 (scratch da60921e9) puts docs/lines/release.md at 12 825 bytes, over the gate's 12 288; the fix's result said within. PR 769 carries it and fits (scratch 1debbdc2c, 12 211 bytes). Comment budget ok on both merges; full gate not run here (no WASM client build).
Limits: GitHub's Ubuntu 24.04 runners, loopback; the profiles differ by a mark, not by a call the server needs.
ready to merge: claude/new-machine, b6deb1d6c (carries PR 758).
ready to merge: claude/host-by-hand, 3911c6233 — merged with or after PR 769, or with release.md trimmed if merged alone (m1).
For the owner: either page's update now runs the new version under the new version's security profile, and undoing it still restores the old server as it ran; both were seen to fail when the line is missing or misplaced. Merge PR 769 and PR 758 comes with it.
