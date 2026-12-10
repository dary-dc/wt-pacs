state: started
started: 2026-12-10 20:14 UTC
heartbeat: 2026-12-10 20:28 UTC
by: wUN7gu1v
outputs: claude/profiles-of-interest c7301fca4 (from claude/release-v0 95c78e0e9); workflow runs 48638365703 (probe overflowed the client buffer), 48638796320 (PASS; 16 mutants, 15 killed, clean-40 uncapped survived the behaviour-only pass)
## Resume
2026-12-10 20:28 UTC: c7301fca4: clean-40 checks its burst spreads over 35 ms or more (the survivor); lab-host.md §10 extended (table of seven, sources quoted), link-profiles.md §4 pointer. Next: read the workflow run on c7301fca4 (gh api "repos/dary-dc/wt-pacs/actions/runs?head_sha=c7301fca4e722c61ca708adb0a2b4c0c06e19daf"), copy workflow and log to docs/queue/PROFILES-OF-INTEREST/, remove the workflow from the branch, scripts/gate.sh --no-browser, finish.
2026-12-10 20:18 UTC: 01b412c09 pushed: seven profiles in lab/host/egress-profile (clean-40, loss1-40, loss3-40, burst1-40, deep-18, far-40, policer-10; the policer a tbf child of netem), a block of checks in egress-profile_test.sh, a temporary workflow .github/workflows/profiles-of-interest.yml (the test, then 8 mutants twice: with and without the argument checks). Sources fetched: Flach et al. SIGCOMM 2016 (policing), Nielsen et al. arXiv 1909.03875 (Gilbert-Elliott on LTE and Wi-Fi). Next: read the workflow run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/profiles-of-interest), fix, then lab-host.md §10 table and link-profiles.md §4 pointer, remove the workflow (copy into docs/queue/PROFILES-OF-INTEREST/), gate.
2026-12-10 20:14 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; H3-ASK-FILL-RUN running, heartbeat 20:13, holding HOST-LOCK, so HOST-ASK-QUEUE-L waits on the lock; this row first due in table order with its needs met). Next: read the brief, docs/transport/link-profiles.md §4, lab/host/egress-profile and link-profile.sh, docs/phone-rows/ links; theory and sources first; then the profiles in the helper with tests, mutated.
## Result
