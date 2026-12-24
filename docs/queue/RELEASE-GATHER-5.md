state: done
started: 2026-12-24 01:21 UTC
heartbeat: 2026-12-24 01:53 UTC
by: YwDvgNpH
outputs: claude/release-gather-5 a4172890d, draft PR 789 into claude/release-v0

## Resume

2026-12-24 01:48 UTC: 2026-12-24 01:48 UTC: draft PR 789 into claude/release-v0 opened; CI at a4172890d: parts, deploy green, gate (product) running (run 51482724580); next: read it, PR body's CI line, done
2026-12-24 01:39 UTC: 2026-12-24 01:39 UTC: waiting on CI gate at a4172890d (run 51482724580); scratch merge onto release-v0 clean, line docs within size; next: read CI, open draft PR into claude/release-v0, line doc, done
2026-12-24 01:28 UTC: 2026-12-24 02:05 UTC: merges + line docs trimmed pushed a4172890d; local: cargo test green, 29 client tests green, mutants red (750 x2, 751 x3, 752 x1); 760's needs the WASM build (not here); next: CI at this commit, PR
2026-12-24 01:22 UTC: 2026-12-24 01:35 UTC: six merges pushed on claude/release-gather-5 bde8f0a0e (conflicts: line docs only); next: gate, tests, mutants, CI, PR
2026-12-24 01:21 UTC: claimed. Next: the brief.

## Result

Gathered over `claude/release-gather-4` `407396ba9`: 750 `c359e3427`, 751 `e7fc1e539`, 752 `e51f8915c`, 760 `aea4cd3fa`, 758 `3911c6233`, 769 `b6deb1d6c`, each `--no-ff`; none left out. 758 and 769 carry PR 740's `claude/deploy-from-zero` `aac8a5790` (five design documents, docs only).
Conflicts were line docs only (transport, client, native, release), both sides kept, then trimmed under 12 288 bytes (`a4172890d`). A scratch merge onto `claude/release-v0` is clean.
Removed, diff against `407396ba9` (**measured** by `git diff --numstat`, inline tests included): server and `common/` +91 −140 lines; client code +103 −99, client tests +85 −13.
Message kinds: server refuses the wire's `end_session`, ignores `?ask=frame:N`, and requires both ends of `stream_frames`. The page drops the `resumed` and `recycled` kinds (their stamps ride the `telemetry` reply), the fields `done.byteCount`, `decoded: false` and `closed.reason`, and `paint-worker.js`'s handler.
Checked (a cloud container; the server's synthetic 2–200-frame test series, loopback; behaviour only, no times): `cargo test` green, 29 client test files green, the probe's desktop smoke green.
Mutants on the merged tree, each red: 750's goodbye dropped and `frame:N` honoured; 751's failed-connect terminate, ack reference guard and paint handler; 752's unopened WebSocket kept. 760's no-wait mutant was not rerun (no WASM build here, none installed).
CI at `a4172890d` (run 51482724580): gate (product), including the viewer check, plus parts and deploy, green. At `bde8f0a0e`, gate (lab) and gate (native) were green. Product was red there only on the line-doc size.
No new problem found. The known minors are carried as reviewed: 752's m1/m2, and 750's M1, whose fix row RELAY-OPENING-ASK-FILL-ONLY is already appended.
For the owner: this branch adds the reviewed simplifications to the deploy batch, and a reader sees nothing different. The page and server stop sending and accepting messages nothing used, about 50 server lines fewer. The leave-promptly fix still works. Two deploy how-to pages come too. Your decision: whether PR 789 follows PR 770 and PR 782 into the release.
