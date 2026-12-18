state: done
started: 2026-12-18 14:46 UTC
heartbeat: 2026-12-18 14:51 UTC
by: AY97NWgk
outputs: claude/report-storage-design, c483ff1f0, PR 570

## Resume

2026-12-18 14:49 UTC: b4af17387: ADR §9 written and pushed on claude/report-storage-design. Next: docs/lines/release.md entry, draft PR into claude/release-v0, gate --quick, done.
2026-12-18 14:47 UTC: Branch claude/report-storage-design from release-v0 262f2969b; context read (ADR §4, §8, deploy README §Visit reports). Next: official sources quoted, then a new section of docs/adr/telemetry-in-production.md, then draft PR into claude/release-v0.
2026-12-18 14:46 UTC: claimed. Next: the brief.

## Result

Done: a design, nothing built, `docs/adr/telemetry-in-production.md` §9 on `claude/report-storage-design` c483ff1f0, draft PR 570 into `claude/release-v0`.
Proposed: the JSON lines stay the record and SQLite is built from them to read (rebuildable); one file a day, closed files copied once and today's file with `rsync --append-verify` every 15 min off the host (loss at most the interval: 90 lines at the host's limit, derived); Litestream (~1 s, needs SQLite as the record) and rqlite (three hosts) compared from official pages, quoted with dates.
Growth: admission limits stay the bound; automated visits dropped at the keep test (`"by":"user"`); closed files compressed; the disk watched and the offer closed before it fills.
Found (R): the README's daily cron keeps only the newest 10 000 lines, dropping users' reports; the host-wide 6 lines a minute refuses real reports past about 2–3 visits leaving a minute; 429s are counted nowhere.
Reading: questions first, then a one-row-a-visit view, checked on SQLite 3.53.1 with five synthetic lines only. Form: optional text alone; attachments wait on a login (OWASP quoted). Removal by visit id; reports kept, feedback text a shorter period.
Fixtures/limits: no real report read; no measurement; the EU regulation's text could not be fetched here and is not quoted.
Gate: `--quick` stops at a missing built WASM in this container (log in this row's folder); check_links and the comment budget pass on the changed files; no CI run fires for this branch.
Plainly: today a user's report is one line in a file on the host; the design keeps those lines forever, copies them to another machine every 15 minutes so a dead host loses at most that much, and builds a database from them only to answer questions, so nothing is ever converted away.
Owner: the host-wide rate, the copy's interval and place, how long reports and feedback are kept, attachments (§9 Open).
