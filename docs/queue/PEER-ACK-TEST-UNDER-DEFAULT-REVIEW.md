state: done
started: 2026-12-26 19:47 UTC
heartbeat: 2026-12-26 19:50 UTC
by: NVWY69rP
outputs: claude/release-next, 1a5f52324, PR 1021 (reviewed; no commit); rows on claude/work-ledger

## Resume

2026-12-26 19:49 UTC: rows pushed (docs/queue/PEER-ACK-TEST-UNDER-DEFAULT-REVIEW/acks.tsv): test passes under bbr, mutant fails; cubic ~1 ACK per 74 datagrams, not 'once in 10' as the comment and §5.5 say; image.yml run 51999453563 dispatched on 1a5f52324; next: wait on it, write result
2026-12-26 19:47 UTC: claimed; reviewing 1a5f52324 (PR 1021): diff read; next: measure client datagrams vs ACKs, redo mutant, read CI and image.yml runs
2026-12-26 19:47 UTC: claimed; reviewing 1a5f52324 (PR 1021): diff read; next: measure client datagrams vs ACKs, redo mutant, read CI and image.yml runs
2026-12-26 19:47 UTC: claimed. Next: the brief.

## Result

Ready to merge: `claude/release-next`, `1a5f523243b4f87f1013ac2853f1e0a3dcb445a9` (nothing to merge: it is the branch's tip, PR 1021).
Blind against the brief's plan (1): the commit touches only `server/src/transport/server.rs`'s test (`client_acks_over_8_mib` names `Congestion::Bbr`, two doc comments) and `docs/native/evidence/computer-receive-cost.md` §5.5; no product line.
Measured (one 4-core cloud container, debug build, loopback only, 3 rounds, both controllers interleaved; rows `docs/queue/PEER-ACK-TEST-UNDER-DEFAULT-REVIEW/acks.tsv`): `bbr` client ACKs over 8 MiB 1 084–1 111 at the default against 89–91 at `peer_ack_every: 10`, pass; `cubic-restart` 80–81 against 68–81, fail, as the brief's counts say.
Mutant redone (`tuning.rs:138` `ack_frequency_config` commented out): 1 086 against 1 015, the check fails; restored.
CI on the commit: gate (product), (lab), (native), deploy, parts, gate-passed green (run 51994843124); image.yml dispatched by this row (run 51999453563): server-tests-arm64 green; its images were still building at the end, left to DEPLOY-CANDIDATE-AGAIN.
Non-blocking: the comment and §5.5 say the client under `cubic-restart` "already ACKs about once in 10"; measured it is about one in 74 (80–81 ACKs for about 5 921 datagrams). The conclusion stands. Appended PEER-ACK-COUNT-WORDING and its review, needing DEPLOY-CANDIDATE-AGAIN done so the deployed tip does not move.
Line doc not touched: a commit on the branch would move the deploy's tip.
For the owner: the corrected test is sound and the deploy can go on. The test now checks the acknowledgement flag under BBR, it still passes, and it fails when the flag is broken on purpose. One sentence understates how rarely the client acknowledges under the default (about one in 74 packets, not one in 10). A small correction is queued for after the deploy.
