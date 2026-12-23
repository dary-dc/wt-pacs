state: done
started: 2026-12-23 14:17 UTC
heartbeat: 2026-12-23 14:19 UTC
by: AbvgCFrL
outputs: docs/queue/DEPLOY-TWO-PROGRAMS-FIX-REVIEW/review.md on claude/work-ledger; ready to merge claude/deploy-from-zero aac8a5790 (PR 740)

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

Blind review of `claude/deploy-from-zero` `aac8a5790` (PR 740) against `14ca74815`: ready to merge: `claude/deploy-from-zero`, `aac8a5790`. Not merged here. Review: `docs/queue/DEPLOY-TWO-PROGRAMS-FIX-REVIEW/review.md`.
B1 closed: step 8's `sed` sets `server_name <name>;`. *Rerun*: the template was rendered with its seven variables, using Python in place of `envsubst`. The one `server_name  _;` matched. The nginx.org quote is verbatim (fetched 12-23).
M1 closed: the 1.25.1 floor for `http2 on;` and the older `listen 443 ssl http2;` (1.9.5), both quotes verbatim from nginx.org.
m1 to m6 closed as asked. Only three files changed, and every hunk belongs to one of these findings.
Gate: the branch already contains `claude/release-v0` (`d38be878b`). Line docs are under 12 288 bytes (`release.md` 12 165). Links: the same 3 unresolved as before, none in this PR. Not run: `nginx -t` (no nginx or Docker daemon here). No CI check run exists on `aac8a5790`.
Minors for the gathering row: n1, m4's std quote is a fragment of a caveat about overcounting and reads stronger than the source; n2, the line doc entry still says "the fix's review is owed".
For the owner, plainly: the two problems from the last review are fixed, and so are the six wordings. Nothing else changed. The work is ready to merge into the release branch.
