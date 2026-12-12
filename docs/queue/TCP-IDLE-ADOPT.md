state: started
started: 2026-12-12 04:16 UTC
heartbeat: 2026-12-12 04:21 UTC
by: iy58rmSf
outputs: claude/tcp-idle-adopt 637c4dc2c (compose, test, gate, README), 524907d9a (theory and the rule, docs/transport/evidence/tcp-restart-after-idle.md); image run 48930271885
## Resume
2026-12-12 04:21 UTC: the change and the rule pushed (claude/tcp-idle-adopt 524907d9a); image workflow dispatched on it (run 48930271885). Next: claude/tcp-idle-adopt-tools from 8840604d9 with lab/host/idle-deploys.sh (h3.py's nginx + the two settings recreated on the host's clock, read back) and its test; adopt_read.py here; then, when HOST-LOCK is free: deploy.sh 524907d9a... published, job clean (300 s x 9), ask T2 32 rounds; then loss1-40 two jobs (600 s blocks).
2026-12-12 04:16 UTC: claimed. Next: theory (RFC 5681 §4.1, RFC 2861 quoted) on a line branch claude/tcp-idle-adopt from claude/release-v0; the per-container sysctl in deploy/compose.yml; the rule committed before any row; the run waits for HOST-LOCK (held by BBR-HOST-THREE at the claim).
## Result
