state: done
started: 2026-12-23 09:28 UTC
heartbeat: 2026-12-23 10:04 UTC
by: P6WMCawQ
outputs: docs/queue/TCP-CONTROLLERS-FIX-REVIEW/findings.md; ready to merge: claude/ws-controller 7cbe995d0 (PR 724), claude/ws-controller-run bd137bdb5 (PR 732); CI gate via claude/release-ws-controller run 51298864799

## Plan

Decided: a blind review of TCP-CONTROLLERS-FIX's two branches against its brief (queue-measure §TCP-CONTROLLERS-FIX) and §Reviews; nothing edited on them, nothing merged.
1. Server change (`claude/ws-controller` 7cbe995d0, PR 724): read the diff against `claude/release-v0`; set/read-back/refused paths; nothing outside the brief; the simpler form looked for (listener vs per-socket; the host-setup change).
2. Tests: rerun `cargo test` for the touched modules and `deploy/host-setup_test.sh`; redo each mutant (no setsockopt, no read-back, refusal that refuses the session) and add any the fix missed.
3. Dial log: `ws-dials.ts` and `summary.py` read; summary_test rerun and mutated.
4. Run against plan: page §12 pushed (299119a2c) before run 51286339376's first counted row; rows recomputed with summary.py and aa_rule.py; claims checked against fixtures; the 3 s-rule question answered; arms at their best.
5. Line-doc size step on a scratch merge onto each target. End: "ready to merge: branch, commit" or fix rows appended.
Checked by: commands' output quoted in findings.md.

## Resume

2026-12-23 09:54 UTC: 09:54: CI gate run 51298864799 still running (deploy job green). Next: its result, then ledger.py done
2026-12-23 09:44 UTC: 09:44: waiting on CI gate run 51298864799 (claude/release-ws-controller, 7cbe995d0). Next: read it, then ledger.py done with findings.md
2026-12-23 09:34 UTC: 09:34: findings pushed (no blocker so far; m1-m3, n1-n3). CI gate run 51298864799 on claude/release-ws-controller at 7cbe995d0 running. Next: read its result, then ledger.py done
2026-12-23 09:31 UTC: 09:31: read both branches; tests and mutants rerun (all killed); summary.md recomputed identical. Next: CI gate via claude/release-ws-controller at 7cbe995d0, line-doc size step, findings.md
2026-12-23 09:31 UTC: 2026-12-23 09:31 UTC: read both branches; server tests rerun (12 ws + flag, green), 5 server mutants and 5 host-setup mutants killed, EPERM shown unprivileged; summary.md recomputed identical; summary/checks mutants killed. Next: release-* CI run, design.md/lines diff, line-doc size step, findings.md
2026-12-23 09:28 UTC: claimed. Next: the brief.

## Result

Done, no blocker: `docs/queue/TCP-CONTROLLERS-FIX-REVIEW/findings.md`.
Ready to merge: `claude/ws-controller`, `7cbe995d0` (PR 724 into `claude/release-v0`); `claude/ws-controller-run`, `bd137bdb5` (PR 732 into `claude/tcp-controllers`).
Server change as briefed: `TCP_CONGESTION` on the WebSocket listener, read back into `ws_congestion=`, a refusal keeps the default with one WARN; host-setup permits `bbr` without moving any default. Shown here: an unprivileged socket is refused (`EPERM`) a controller not on the permitted list.
Tests rerun green; 15 mutants redone across server, host-setup, summary.py and check 1, every one killed. CI's whole gate green on `7cbe995d0` (run 51298864799, via `claude/release-ws-controller`).
Run: page §12 at `299119a2c` before both runs; 240 rows name it; `summary.md` recomputed line for line; §12.1's figures hold inside 20 Mbit/s, 40 ms, two loss forms, GitHub runners.
Minors: m1 `run_server`'s wiring untested (a mutant passing `"bbr"` survives every server test); m2 two §12.1 figures (first dial "every" 0.13 s: 3 of 240 took 1.1–1.25 s; a byte median from a mixed count); m3 design.md labels §10's derived 17 of 40 as measured; n1–n3.
In plain words: the server change does what it says, its tests catch it breaking, and the numbers on the page come out of the rows. The WebSocket fallback now gets BBR on a stock host, which on a lossy link fills 3 to 6 times faster and rarely reconnects.
Line doc not edited: the review pushes nothing to the reviewed branches.
