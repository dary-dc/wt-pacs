state: started
started: 2026-12-10 20:14 UTC
heartbeat: 2026-12-10 20:18 UTC
by: wUN7gu1v
outputs: claude/profiles-of-interest 01b412c09 (from claude/release-v0 95c78e0e9)
## Resume
2026-12-10 20:18 UTC: 01b412c09 pushed: seven profiles in lab/host/egress-profile (clean-40, loss1-40, loss3-40, burst1-40, deep-18, far-40, policer-10; the policer a tbf child of netem), a block of checks in egress-profile_test.sh, a temporary workflow .github/workflows/profiles-of-interest.yml (the test, then 8 mutants twice: with and without the argument checks). Sources fetched: Flach et al. SIGCOMM 2016 (policing), Nielsen et al. arXiv 1909.03875 (Gilbert-Elliott on LTE and Wi-Fi). Next: read the workflow run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/profiles-of-interest), fix, then lab-host.md §10 table and link-profiles.md §4 pointer, remove the workflow (copy into docs/queue/PROFILES-OF-INTEREST/), gate.
2026-12-10 20:14 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; H3-ASK-FILL-RUN running, heartbeat 20:13, holding HOST-LOCK, so HOST-ASK-QUEUE-L waits on the lock; this row first due in table order with its needs met). Next: read the brief, docs/transport/link-profiles.md §4, lab/host/egress-profile and link-profile.sh, docs/phone-rows/ links; theory and sources first; then the profiles in the helper with tests, mutated.
## Result
