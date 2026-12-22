state: done
started: 2026-12-22 04:00 UTC
heartbeat: 2026-12-22 04:05 UTC
by: 5ssNs9iU
outputs: ledger 0b47cdb92 (page.md); claude/phone-sitting-builds ce0d855ac (phone-sitting-server.yml, run 50968218403); no PR

## Plan

The brief carries the plan; this records the choice. Decided: option (b), the dev image of P1's server built on
`claude/phone-sitting-builds`'s CI. (a) is ruled out for the sitting: no row of this file pushes to `claude/release-v0`
(the file's head), so a release commit holding `9d1c98fe4` waits on a merge nobody is scheduled to make, and its image
would carry the release tip's server rather than P1's. P1's server is `claude/lab-tools` `0e3174c89`'s: PRs 614 and 602
touch no `server/`, `lab/server-telemetry/`, `deploy/` or Cargo file (read, `git diff --stat`). Steps: a new workflow
`phone-sitting-server.yml` on the builds branch (push-only, `contents: read`, no secret, no registry push, actions pinned
as `phone-sitting-builds.yml` has them), one runner per platform as `image.yml` does, `docker compose -f deploy/compose.yml
build server` with the dev features at `0e3174c89`, `docker save | gzip` with SHA-256 as an artifact; the page's server
paragraph, `up`, `docker pull`/seccomp lines and the native-arms reason corrected; m1, m2, n1. Checked: `pub remote` in
`path.rs` at the built commit, read in the job's log; the `up` line names the loaded tag.

## Resume

2026-12-22 04:04 UTC: 04:25 UTC: page corrected at ledger 33d0b553e (B1 text, m1, m2, n1). Next: run 50968218403 (phone-sitting-server) ends; add its two artifacts' SHA-256 to §Builds, read 'pub remote' in its log.
2026-12-22 04:01 UTC: 04:15 UTC: workflow phone-sitting-server.yml pushed on claude/phone-sitting-builds 7c0c06083. Next: read its run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/phone-sitting-builds), then correct page.md (B1 server paragraph, up/pull lines, m1, m2, n1).
2026-12-22 04:00 UTC: claimed. Next: the brief.

## Result

B1, m1, m2, n1 of `docs/queue/PHONE-SITTING-PLAN-FIX-REVIEW/findings.md` corrected in place in
`docs/queue/PHONE-SITTING-PLAN/page.md` (ledger `33d0b553e`, `0b47cdb92`). B1: option (b). The server of steps 1-3 is the
dev image of P1's server, `claude/lab-tools` `0e3174c89` (PRs 614 and 602 touch no server, telemetry, deploy or Cargo
file: read), built by the new `phone-sitting-server.yml` on `claude/phone-sitting-builds` `7c0c06083`, run 50968218403,
amd64 and arm64 green, each a `docker save` artifact with its SHA-256 and image id in §Builds; the host checks and
`docker load`s it and `up` runs that tag. (a) was not taken: no row pushes to `claude/release-v0`, so it would wait on an
unscheduled merge. The "adds only server tests" sentence is replaced by the three commits it missed. Measured here: both
job logs print `pub remote: String` (path.rs line 39) at the built commit; both artifacts pass `sha256sum -c`; the amd64
binary lists `--raw-quic` and carries `remote` among the path row's fields. Not run under docker, not on the host or a
phone. m1: each check has its own `--net-log` under `$OUT/checks/`. m2: C7 adds `--pace 937`. n1: `up` waits for the
transport file. Line doc: `docs/lines/transport.md` on the builds branch (`ce0d855ac`).
For the owner: the sitting's server is now a file built by CI from the exact code the page is tested with, which records
the phone's address in each row; it is copied to the lab host and loaded there, so nothing waits on a release merge.
Its review, PHONE-SITTING-PLAN-FIX-2-REVIEW, is next.
