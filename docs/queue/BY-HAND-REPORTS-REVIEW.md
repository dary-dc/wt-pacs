state: blocked
started: 2026-12-23 17:50 UTC
heartbeat: 2026-12-23 17:54 UTC
by: 9avPfH9q
outputs: docs/queue/BY-HAND-REPORTS-REVIEW/findings.md on claude/work-ledger; nothing on claude/host-by-hand

## Plan

Decides: whether `claude/host-by-hand` at `07d98c371` (BY-HAND-REPORTS: `de2b231cb`, `07d98c371`; beside it `59896d4e3`) does what its brief asks, ready to merge or fix rows.
1. Read the diff `9b10dfb64..07d98c371` against the brief's plan (1)-(3): VISIT_REPORT render, REPORTS=0 404, check() 204, folder on *What lands*, undo copy line, update/way back keep the log, certbot hook, by-hand.yml NEW/OLD and report counts, check.mjs over both transports on 1.24.0 and no-HTTP/2.
2. The claims rerun: read runs 51397703449 and 51395507554 via `gh api` (jobs, conclusions, the steps that assert counts); recompute the 4.2 s from artifacts if present.
3. The mutant redone: diff the mutant branch against its parent (only `VISIT_REPORT=` emptied?), and where the container can, render `page()` locally with and without it.
4. The three extra checks: alias for `/series/metadata` → `/srv/wt-pacs-studies/`; workers can reopen the log after rotation (ownership/mode of the folder vs nginx's worker user, `nginx -s reopen`/USR1); the report's inner-hop port 8765 as a setting. Each absent = a finding.
5. Nothing outside the brief changed; the simpler form looked for. Findings in `docs/queue/BY-HAND-REPORTS-REVIEW/findings.md`; blockers append a fix row and its review.

## Resume

2026-12-23 17:53 UTC: claims reread: run 51397703449 4/4 green at 07d98c371, counts and 4.2 s hold; mutant clean and red. Three brief checks all absent from the page (alias /studies/, workers' reopen blocked by the root 0700 folder, 8765 fixed). Next: findings.md, fix row + review appended, done blocked
2026-12-23 17:50 UTC: claimed. Next: the brief.

## Result

Three blockers, not merged: `claude/host-by-hand` at `07d98c371` (PR 758); findings in `docs/queue/BY-HAND-REPORTS-REVIEW/findings.md`.
Holds (*measured*, read from the job logs): run 51397703449 four jobs green; eight 204s per REPORTS=1 job and eight 404s with REPORTS=0; 1 then 2 team lines, no automated one; Chromium 3/3 exact over WebTransport and the WebSocket on 1.24.0 and no-HTTP/2; 4.2 s stop-to-healthy on all eight updates. The mutant (`7b082f386`) differs from its parent only by `VISIT_REPORT=` emptied, red at the 204. certbot quotes verbatim.
B1: the rendered site keeps `alias /studies/…` for `/series/metadata`, a folder the host lacks: 404 for a viewer opened with no `?series=` (the proof always passed one).
B2 (*theory*, nginx's docs and 1.24.0 source quoted): nginx's workers reopen logs by path and keep the old file when that fails; the reports folder is root's 0700, so after any `nginx -s reopen` a rotated `visits.log` keeps receiving reports and the error log gets an `[emerg]`; the master also chowns the file to the worker user. The page says nothing about rotation.
B3: the inner hop's 8765 is fixed in `page()` and the image's `proxy_pass`; step 1 stops a host that uses 8765 and gives no way on.
m1: `REPORTS` renames the image's `VISIT_REPORTS`. m2: the proof never opens without `?series=`.
Appended: BY-HAND-REPORTS-FIX (no needs) and its review; BY-HAND-ANY-HOST now needs the fix's review (same branch). Line doc not touched: the fix row pushes that branch next.
For the owner: the telemetry part works as the page says, proven on four machines. Three gaps remain before you follow it on a real host. A viewer link without a series name shows nothing. Rotating the reports log would quietly send reports into the old file. And the page cannot be used where port 8765 is already taken. A fix row is queued for all three.
