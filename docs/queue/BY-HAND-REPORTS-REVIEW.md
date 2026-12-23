state: started
started: 2026-12-23 17:50 UTC
heartbeat: 2026-12-23 17:53 UTC
by: 9avPfH9q
outputs: (none yet)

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
