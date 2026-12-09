# RELEASE-V0-SUMMARY

state: done
started: 2026-12-09 00:48 UTC
heartbeat: 2026-12-09 00:51 UTC
by: 2WhSfNhH
outputs: claude/release-v0 78c0175e9 (docs/lines/release.md §V0, one screen, and its Last verified entry); nothing merged; PR 509 untouched
## Resume
Done. Next: RELEASE-V0-SUMMARY-REVIEW. (The claim commit wrote `by: 1BSzJmyb`, the wrong end of the session id; this is the same session.)

## Result

1. `docs/lines/release.md` §V0 on `claude/release-v0` (`78c0175e9`): what the branch carries over `main` in seven groups, each
   with its review and the gate run on it; what is measured and where; what is open and whose; the word. *Read* only: from git
   (`main` an ancestor, 334 commits ahead, none behind), the three gathers' status files and their blind reviews, PR 509's body,
   the host rows' status files and the evidence files on the branch. Nothing run or timed here; link check 0 unresolved.
2. Measured numbers quoted with their fixtures: loopback/emulated on one cloud VM (admission tie, +0.2 ms crowded; dialling link
   0.97 RTT; warm list ~3 RTT and 434 KB a visit; fsync +82 ms on 107 MB) and over the internet from GitHub-hosted runners to the
   ~50 Mbit/s lab host whose ceiling is not measured (clip exact 18/18 in 3-4 s; T7 a tie, 54/54; 4434 lossless 1.2-1.8 s, 9/9).
3. Found while reading: PR 509's body lists only the first gather (the section says so); no gather row is queued for the reviewed
   branches waiting (`v0-test-gaps-client-2`, the three host-check branches, paint-edge-row/snapped-quad); the idle-downloader leak
   (V0-TEST-GAPS-CLIENT-2-REVIEW m2) has no row. For the coordinator.
4. Fixtures and limits: a reading row; no gate run (docs only), no host, no phone.

**For the owner, in plain words.** The V0 branch now opens with one screen that says what it would add to `main`: the two
earlier releases (the phone's screen and list, full screen, the faster open), the front door (only your pages may connect, a cap on
connections, certificates that renew themselves, a health check, a security audit of the libraries), the rule that a picture which
fails its check is never shown, and the lab host's tooling. Each piece was reviewed by a second session and the full test gate passed
on the combined branch. What is measured is mostly on simulated links; over the real internet the host has only shown that every
frame arrives exact, not yet how fast under load. Your decisions: whether to say "merge #509" now or after the reviewed pieces still
waiting join, who may open a study, the API page's six choices, and closing the old PRs into `main`.
