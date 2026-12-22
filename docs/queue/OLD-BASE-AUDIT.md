state: done
started: 2026-12-22 00:04 UTC
heartbeat: 2026-12-22 00:33 UTC
by: Hgu8yyTT
outputs: claude/old-base-audit 026837e23, PR 600 (draft into claude/release-v0), CI gate green run 50932720507

## Resume

2026-12-22 00:14 UTC: All corrections pushed (026837e23), draft PR 600, audit list on ledger. Waiting on CI gate run 50932720507 on claude/release-old-base-audit; then ledger.py done.
2026-12-22 00:12 UTC: Studies corrected at cbf51c288. Next: docs/queue/OLD-BASE-AUDIT/audit.md on the ledger, line docs, draft PR, done.
2026-12-22 00:06 UTC: Stream-shape lines corrected at cbf4c1228 (transport/design.md x2, transport-conclusions.md x2, CLIENTS.md x3, rig-limits.md, README.md); check_links 3 unresolved before and after. Next: apply the six studies' audit (subagents running), then audit table in docs/queue/OLD-BASE-AUDIT/audit.md, draft PR.
2026-12-22 00:05 UTC: Auditing the six studies' code claims against release-v0 aa8e4958e (three subagents, two studies each); stream-shape lines next. Nothing new pushed yet beyond the branch.
2026-12-22 00:04 UTC: Branch claude/old-base-audit from claude/migration-docs-review 45954012a (contains release-v0 aa8e4958e and PR 592's fixes). Next: list code-based claims in the six studies with commit read at; re-read at release tip; correct; stream-shape lines.
2026-12-22 00:04 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: the six studies' code claims re-read at `claude/release-v0` `aa8e4958e`, on `claude/old-base-audit` from `claude/migration-docs-review` `45954012a` (PR 592 with its fixes); draft PR 600 into `claude/release-v0`, CI gate green (run 50932720507 on `claude/release-old-base-audit`, `026837e23`). The container could not run the gate (no built WASM client); `check_links.py` 3 unresolved before and after, comment budget ok.
List: `docs/queue/OLD-BASE-AUDIT/audit.md`. About 110 claims hold. 17 differed and are corrected in place, each one dated.
Conclusions that move: network-change.md §4's slow-start bands assumed `cubic-restart`'s 12 000 B. The release's default `bbr` starts at 240 000 B, so the bound there is about +1R, not +3R, and a run against the release must name its `--congestion`.
app-shell-options.md: a dialling link (`?port=`) dials before the transport file and refuses another client, so "client unchanged" holds only for plain links; the shell's fetches also include the visit report.
connection-migration.md §5's commands need `--allow-origin` at the release.
Pinned crates (*source*): `diff -r` of quinn-proto 0.11.18→0.11.19 and quinn-udp 0.5.15→0.5.16 (sha256 matched) leaves every function read unchanged. Versions and patch hunks are corrected in migration-mechanics.md and native-migration.md.
The path rows' `remote`, `handover.py` and `pace=` exist only through PR 592's port. A measurement-3 server built from PR 590 alone lacks `remote`.
Stream shape corrected to one stream a frame with asks ranked above the fill: transport design.md (2 rows), transport-conclusions.md (2 places), CLIENTS.md (3), rig-limits.md, README.md.
Seen, not corrected (out of scope): transport design.md's controller row still names `cubic-restart`.
Ready for OLD-BASE-AUDIT-REVIEW, after PR 592.
In plain words: the migration write-ups had read an older copy of the code. Nearly all of it still matches the release. The main real change is that the release starts faster after a reconnect than the write-up assumed, so one cost estimate there was too pessimistic. The old "one shared stream" wording is fixed everywhere it still claimed to be current.
