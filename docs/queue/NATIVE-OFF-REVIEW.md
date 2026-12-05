state: started
started: 2026-12-05 23:46 UTC
heartbeat: 2026-12-05 23:49 UTC
by: Fd2ftN3C
outputs: findings in this file, from claude/native-off 3919e7d04 (PR 496); not merged
## Resume
2026-12-05 23:49 UTC: diff read; plain `cargo build` (no native crate), `cargo test -p series-server` (154+7+1 ok), `cargo test -p native-client` (16 ok, 1 ignored) green on 3919e7d04 in /tmp worktree. Next: mutants (ALPN always / never / flag dropped from native test server), image build if a container runtime starts, then findings.
