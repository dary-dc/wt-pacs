state: done
started: 2026-12-24 22:09 UTC
heartbeat: 2026-12-24 22:25 UTC
by: pigmyDvp
outputs: findings docs/queue/NATIVE-KEEP-ALIVE-ARM-REVIEW/findings.md, ledger 881fcb820; reviewed claude/native-keep-alive-arm 1bd3aa49f, PR 834; fix rows NATIVE-KEEP-ALIVE-ARM-FIX, -REVIEW

## Plan

Decided: whether PR 834 (`claude/native-keep-alive-arm`) is ready, or which fix rows it needs. Not merged (its row).
1. `E-os-ka` against `E-os`: diff `phone.py`'s two arms and the client's code path; any behaviour beyond `keep_alive_interval` (the `pings=` field, defaults, the `native` refusal) is a finding.
2. The interval's reason: read the server's idle timeout from `server/` and the client's from `lab/switch-client`, quinn's keep-alive semantics from its source; check 1500 ms against them and the 937 ms pace claim.
3. Rerun the claims: switch-client tests, the new PING test and its mutant; `phone_test.py` and its mutants; Sitting 3 command on the fake adb; the CI run's SHA-256 against the artifact.
4. Nothing outside the brief changed; the simpler form looked for; the line-doc size step on the merged tree.
Ends "ready to merge: branch, commit" or fix rows appended with their review.

## Resume

2026-12-24 22:21 UTC: 22:50 UTC: CI run 51673069305 SHA-256 recomputed (match), workflow pinned and scoped, line doc 12 234 B on the merged tree (= branch, base tip e57be3345). Findings: M1 keep-alive one-shot per receive-quiet (quinn-proto connection/mod.rs:1946,2003-2008), M2 §1.6's own cell C0-ka never run. Next: findings.md, fix rows appended, done
2026-12-24 22:16 UTC: 22:35 UTC: read the diff and quinn-proto 0.11.19's keep-alive and idle source; 31 switch-client tests pass; PING test mutant killed; 4 phone_test mutants killed. Next: phone_test flake check (a_sigterm_with_wifi_off failed once of 4), CI run SHA, line-doc size on merged tree, findings.md
2026-12-24 22:09 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge; two blockers append NATIVE-KEEP-ALIVE-ARM-FIX and its review (ledger `881fcb820`). Findings: `docs/queue/NATIVE-KEEP-ALIVE-ARM-REVIEW/findings.md`. Reviewed `claude/native-keep-alive-arm` `1bd3aa49f` (PR 834; merge base = its target's tip `e57be3345`).
Rerun (4-core container; no phone, emulator or lab host): 31 switch-client tests pass; the PING test kills `keep_alive_interval(None)`; four `phone_test.py` mutants killed; CI run 51673069305's artifact re-hashed, `7a3616ad…027ea9`, ELF aarch64; workflow scoped and pinned; line doc 12 234 B; Sitting 3's 101/143 min and 2.4–3.6 GB recomputed. The Sitting 3 command was not rerun on the fake adb (`phone_test.py`'s whole run covers every arm there).
`E-os-ka` differs from `E-os` by the keep-alive alone (*from source*: the flag is local, and with it absent the config is quinn's default). 1.5 s sits well under both peers' 30 s idle timeout (server `server.rs:296` plus quinn's default). Sitting 3's server flags were not read.
M1 (*theory, from source*): quinn-proto 0.11.19 starts the keep-alive timer only when a packet arrives, and it sends one PING then (`connection/mod.rs:1946`, `:2003–2008`, `:1205–1208`). So §5.3's "bounds the quiet after a change to about 1.5 s on the new path" is wrong. The arm's predicted tie holds, and more firmly.
M2: the keep-alive's own test in `quic-part-levers.md` §1.6 is C0 with a keep-alive, emulated, against C0 and E-err. It has never run. The phone arm instead is `E-os` with it, which is predicted to tie at 1.2 GB. The fix runs §1.6's test for free and lets it pick N's arm.
m1 a test's doc comment split from its test; m2 `phone_test.py` reads the fake adb's state file mid-write (2 failures in 20 runs on the branch, 0 in 25 on its parent); m3 the pace check leaves out the round trip.
The line doc is not updated here: the branch is not this row's, and `native.md` is 54 B under its limit.
For the owner: the keep-alive arm was built correctly and differs from "move" only by the ping. But the network library sends that ping once, when the line first goes quiet, not every 1.5 s. So on a phone it cannot do the thing the plan says it buys. The case the keep-alive was really proposed for is the plain client with no move code, letting the connection move by itself. That case has never been tried, and it costs nothing to try on the emulator. The fix row tries it first and only then decides which keep-alive arm, if any, spends phone data.
