state: done
started: 2026-12-26 19:07 UTC
heartbeat: 2026-12-26 19:39 UTC
by: JbTbSdV9
outputs: claude/release-next, 1a5f52324, PR 1021

## Resume

2026-12-26 19:21 UTC: 1a5f52324 pushed; local gate stops at prerequisites (no WASM build in container), server cargo test 198 pass; CI lab+native green, product failed on a 503 fetching the seccomp profile, re-run requested (run 51994843124); next: read its result, then ledger.py done
2026-12-26 19:09 UTC: pushed 1a5f52324 on claude/release-next (test names bbr, page §5.5); next: scripts/gate.sh --brief, then CI on PR 1021
2026-12-26 19:07 UTC: claimed. Next: the brief.

## Result

Done: `1a5f52324` on `claude/release-next` (PR 1021), plan (1). The test's `client_acks_over_8_mib` names `Congestion::Bbr`; its doc comment says the claim holds under a paced sender and is not testable under `cubic-restart` on loopback. Removes nothing; no product line changes.
Measured (one 4-core cloud container, debug build, loopback only): under `bbr` client ACKs over 8 MiB 1 251–1 702 at the default against 89–92 at `peer_ack_every: 10`, 3 runs, pass. Mutant (ACK_FREQUENCY not sent, tuning.rs line commented): 1 721 against 1 345, the check fails; restored.
The lever's page: `docs/native/evidence/computer-receive-cost.md` §5.5 says the flag does almost nothing under `cubic-restart` on loopback (DEPLOY-CANDIDATE's 6 interleaved rounds: 68–99 against 73–93), theory labelled.
CI on `1a5f52324`: gate (product), (lab), (native), deploy, parts, gate-passed all green; product's first attempt failed on an HTTP 503 fetching Docker's seccomp profile (`deploy/seccomp-uring.sh --check`), green on re-run. image.yml's server-tests-arm64 not dispatched here (DEPLOY-CANDIDATE-AGAIN's). Local `scripts/gate.sh` stops at prerequisites (no WASM build in this container); `cargo test` in server/: 198 pass.
Line doc not touched: the brief says nothing else on the branch.
For the owner: a server test of a lab-only flag broke when Cubic became the default, because Cubic already makes the client acknowledge rarely on a loopback link; the test now says it checks the flag under BBR, where it still cuts acknowledgements about fifteen-fold, and the flag's page records that under the default it changes almost nothing. No product behaviour changed.
