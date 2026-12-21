state: done
started: 2026-12-21 22:38 UTC
heartbeat: 2026-12-21 23:18 UTC
by: Q9sDSCVW
outputs: claude/migration-docs 53baca07f, PR 592 (draft, not merged); claude/release-migration-docs 53baca07f; probe claude/release-migration-docs-probe 27068011a

## Resume

2026-12-21 23:11 UTC: PR 592 body updated; waiting on the probe's CI run 50920448465 (claude/release-migration-docs-probe 27068011a); next: read it, ledger.py done
2026-12-21 23:00 UTC: CI gate on 53baca07f red only at check_links: 3 study links (2 wait for PR 585, 1 quoted anchor in mechanics §5), not edited (brief). Probe 27068011a on claude/release-migration-docs-probe (links resolved, not for merge) to read the rest of the gate. Next: read that run, PR 592 body, done
2026-12-21 22:54 UTC: 53baca07f: CI gate failed on 8db5/ed3e at line-doc size (codecs 15556, release 12893); fixed: migration work moved to transport.md T8, release entry shortened. Next: read CI on 53baca07f at claude/release-migration-docs, PR 592 body, line doc, done
2026-12-21 22:46 UTC: 8db5a6a6c: all four merged; handover.py reads the new rows (moved), check_links 6 (3 base + 2 PR 585 + 1 quoted anchor in mechanics §5). Pushed as claude/release-migration-docs; next: read CI's gate there, line doc, PR 592 body, done
2026-12-21 22:45 UTC: c659add93: by-platform and mechanics merged, the §3 line added. Next: merge network-change-theory, check handover.py and path-stats.sh, check_links, push as claude/release-migration-docs, read CI
2026-12-21 22:42 UTC: 4bd: integration test pushed; mutants constant address (both tests fail) and read-once (integration fails) killed. Next: full cargo test with/without telemetry, absence check, then merge by-platform, mechanics, network-change-theory
2026-12-21 22:40 UTC: b64dff9eb: migration-official merged, path.rs = release sampler + remote, test carried; server-telemetry tests 32 pass. Next: an integration test that the server's rows follow a port change (kills read-once), cargo test server with/without telemetry, mutants
2026-12-21 22:38 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: all eight study branches on `claude/migration-docs` (tip `53baca07f`, draft PR 592 into `claude/release-v0`, not merged); the release had not moved (`aa8e4958e`).
Port (merge `b64dff9eb`): `lab/server-telemetry/src/path.rs` is the release's sampler plus `remote`, the client's address read from the connection at each sample; `closed`, `sent_bytes` and the release's tests unchanged; `29ed6b663`'s test carried. New: a server test that path rows follow a client's port change (`telemetry` only; `dial_raw_from` identical to PR 589's).
Then `claude/migration-by-platform` 3210857e9, `claude/migration-mechanics` bfb3a29e2, `claude/network-change-theory` 363ae8df5, `--no-ff`; every conflict in documents, both sides kept. The owed §3 line is in `migration-mechanics.md`. SPLIT-RUN-PROTOCOL-FIX-2 not done: owed.
Measured (one cloud container, loopback): `cargo test -p series-server` 167 pass, `--features telemetry` 173; `server-telemetry` 32. Mutants: a constant address fails both tests; an address read once fails the server test. `check_telemetry_absent.sh` OK. `handover.py` tests pass, and it classes the new rows' port change `moved`; `path-stats.sh` reads only lines and `closed`, unchanged.
Line docs were over 12 288 bytes (the gate's first red): the studies' work moved from `codecs.md` to `transport.md` T8; `release.md`'s finished deploy-agent entry left to git.
CI gate on `claude/release-migration-docs` 53baca07f: red at `check_links.py` only, on 3 study paths not edited here (`lab/switch-client/` twice, on PR 585; a quoted `#asks-first-2026-12-02` in `migration-mechanics.md` §5). The same tree with those 3 resolved (`claude/release-migration-docs-probe` 27068011a, not for merge): gate and deploy green, run 50920448465.
Committed rows: only the 12-07 dry run's, loopback addresses. Not done here: anonymising `remote` in rows `path-stats.sh` collects from a deployment.
Owner: let the review fix the 3 links (a one-line edit each) or land PR 585 first; whether `path-stats.sh` should scrub `remote`.
In plain words: the migration write-ups and their measuring tool are now all on one branch built on the release, with the tool rewritten to fit the release's version and tested. The automatic check passes except for three cross-references inside the studies that point to things not yet in the release; this job may not edit the studies, so the review or you decide.
