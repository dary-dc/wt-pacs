state: done
started: 2026-12-24 11:29 UTC
heartbeat: 2026-12-24 11:34 UTC
by: xpRM5xgc
outputs: reviewed claude/reports-in-server-build 6280cb2bf (PR 795); docs/queue/REPORTS-BEHIND-TUNNEL-REVIEW/findings.md

## Plan

Decides: whether `claude/reports-in-server-build` at 6280cb2bf (merge 8c14ea0d5, PR 795) is ready to merge, or which fix rows it needs.
1. The merge: both sides kept (`git diff` of each parent against the merge; conflict files' resolutions read), nothing outside the brief.
2. Plan (a) as built: under `--websocket-behind-proxy` a report's rate keyed on `X-Real-IP`, none → 400; `reports_url` on the page's origin.
3. Claims rerun: `cargo test -p series-server`; the new test; mutants redone (rate on socket peer; place not held; schema 1..=4).
4. Deploy tests, entrypoint tests, CI run 51571431711 on the mirror read at that commit.
5. Simpler form looked for. End: "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-24 11:32 UTC: 11:50 cargo test -p series-server 181 ok at 6280cb2bf; mutants M1-M4 each fail a test; next: deploy tests, CI run, nothing-outside-brief diff
2026-12-24 11:30 UTC: 11:40 plan pushed; merge read (server conflicts fields only, websocket.rs answer() holds plan (a)); next: cargo test -p series-server at 6280cb2bf, then mutants
2026-12-24 11:29 UTC: claimed. Next: the brief.

## Result

No blocker. `claude/reports-in-server-build` `6280cb2bf` (merge `8c14ea0d5`, PR 795): the merge keeps both sides (server.rs fields only;
compose 811's and #792's flag with 795's reports; nginx's receiver gone). Plan (a) holds: behind the proxy one reader, `X-Real-IP` (none: 400),
for the upgrade's place and the report's rate. Rerun here: `cargo test -p series-server` 181 ok; deploy, dev-server, viewer telemetry tests ok;
mutants M1 (rate on peer), M2 (place dropped), M3 (schema 1..=4), M4 (no header falls back to peer) each fail a test. CI run 51571431711 at
`6280cb2bf` green, every job, the deploy job's report through nginx's 443 tunnel kept. Line docs within size on the merged tree.
Minor m1: ADR telemetry §10.6's "both carry the tunnel's one address … in published mode" now stale. Found (derived): with
`WEB_HOST_NETWORK=1` every tunnelled reader still counts as one address; appended WEB-HOST-TUNNEL-READER (held on the owner's §10.6 (b))
and its review. Findings: `docs/queue/REPORTS-BEHIND-TUNNEL-REVIEW/findings.md`. Not run here: the whole gate (no wasm-pack).
Line doc not touched: the branch is not this row's to push.
For the owner, plainly: the merge does what was asked: behind nginx each reader's reports are limited per reader, not all lumped as one,
tests and CI prove it, and it can be merged. If you choose to put nginx on the host's network (§10.6 (b)), the same lumping comes back
there; a held row is ready for that case.
ready to merge: claude/reports-in-server-build, 6280cb2bf
