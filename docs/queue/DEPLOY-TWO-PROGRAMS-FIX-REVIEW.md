state: started
started: 2026-12-23 14:17 UTC
heartbeat: 2026-12-23 14:19 UTC
by: AbvgCFrL
outputs: (none yet)

## Plan

Decided: a blind review of `claude/deploy-from-zero` at `aac8a5790` (PR 740) against `14ca74815`, the tip DEPLOY-TWO-PROGRAMS-REVIEW read.
1. The diff `14ca74815..aac8a5790`: every hunk maps to B1, M1 or m1-m6; anything else is a finding.
2. B1: the `sed` after the render gives `server_name <name>;` (rerun: render the template with the seven variables, apply the step's `sed`); the nginx.org quote checked verbatim.
3. M1: the 1.25.1 floor and the `listen 443 ssl http2;` form, both quotes checked against nginx.org.
4. m1-m6 each read against the finding's ask, and against `deploy.sh`, the template and `entrypoint.sh`.
5. Gate on a scratch merge onto `claude/release-v0`: line doc size, links. CI on `aac8a5790` read.
Not merged (the row's table line). Ends "ready to merge: branch, commit" or fix rows; minors only as minors.

## Resume

2026-12-23 14:19 UTC: review pushed at docs/queue/DEPLOY-TWO-PROGRAMS-FIX-REVIEW/review.md: ready to merge claude/deploy-from-zero aac8a5790; next: ledger.py done
2026-12-23 14:17 UTC: claimed. Next: the brief.

## Result
