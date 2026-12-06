state: started
started: 2026-12-06 16:41 UTC
heartbeat: 2026-12-06 16:53 UTC
by: Gj5gnW2W
outputs: (pending) claude/digest-two-hosts
## Resume
Recipe: `docs/queue/DIGEST-TWO-HOSTS/run.sh` (this branch): `scripts/demo-series.sh OUT dbts_b1 dbts_c1 dbts_a1` at `main` `ab2cc0fb0`,
SHA-256 of every output file, the host's CPU and tools. Host A is this session's container (running since about 16:45 UTC,
`bash run.sh RESULT_DIR`). Host B is a helper cloud session (`session_...ZTDm9zubuEXsN7A`, no row claimed) that runs the same
script and pushes its files to `digest-host-b/` on `claude/digest-two-hosts`. Next: both sha256.txt files compared with
`diff`; the result here with host A's files under `docs/queue/DIGEST-TWO-HOSTS/host-a/` and B's copied to `host-b/`.
A resume: if host B's branch is pushed, rerun host A with the same command and compare; otherwise run the script twice in
two fresh sessions.
