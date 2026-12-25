state: done
started: 2026-12-25 20:46 UTC
heartbeat: 2026-12-25 20:52 UTC
by: 2KBbVkpZ
outputs: findings docs/queue/NATIVE-CHANGE-ON-APPLE-REVIEW/findings.md; PR 907 reviewed at 4c498a1b2, not merged

## Plan

Blind review of PR 907 (`claude/native-change-on-apple` 4c498a1b2), §Reviews of `docs/queue-measure-2026-12-22.md`; not merged.
1. Pre-registration: the page at 38099f44e is older than the first counted run (51825213115); the amendment 5896dd0f5 after the void run changes only the fixture, not outcomes or predictions.
2. Rows are what the page says: arms, seeds, counts, interleaving recomputed from rows/<runner>/rounds.tsv and the per-round TSVs.
3. Numbers recomputed (frames 64/64 and 17/64, 1.024 bytes per byte needed, 93-113 ms to EADDRNOTAVAIL, monitor 0 of 48).
4. The monitor's times read against the interface's own (the cut's stamp, ifconfig/route events in where.txt or logs).
5. Claim stays inside fixtures (loopback, feth, macOS runners); any arm below its best (timeouts, pace, migrate's rebind path).
6. Code: switch-client's two tests rerun where the container can (Linux), one mutant redone; nothing outside the brief changed.
7. Argue (theory, labelled) what an iPhone could do that the runner cannot show.
Output: findings in docs/queue/NATIVE-CHANGE-ON-APPLE-REVIEW/findings.md; blockers append fix rows and their reviews.

## Resume

2026-12-25 20:48 UTC: rows checked: committed rows byte-identical to run 51825213115's artifacts; waits recomputed (first failed send 0.1-0.8 ms after the next ask, 92.6-113.2 ms after the cut: the pace). Next: switch-client tests and a mutant (cargo test -p switch-client in /tmp/wt-nca), then findings.md
2026-12-25 20:46 UTC: claimed. Next: the brief.

## Result

Done, no blocker: PR 907 (`claude/native-change-on-apple` `4c498a1b2`) ready to merge, not merged (the brief). Findings: `docs/queue/NATIVE-CHANGE-ON-APPLE-REVIEW/findings.md`.
Checked (*measured*): the page at `38099f44e` precedes every run; the amendment changes the fixture only; the committed rows are byte-identical to run 51825213115's artifacts; every cell recomputed (controls 64/64, 1.024; `loss` and checks 17/64, one 18/64, 1.026, one connection); `cargo test` 28 passed, one mutant killed, one survives (m1); CI `gate` green on `4c498a1b2`.
Monitor against the interface: the monitor listed only `en0` at every client's start while `feth0`/`feth1` were up and active, so its silence is blindness, not lateness. The loss's own moment is not recorded: only the command's start and exit, 41–182 ms apart. The first failed send comes 0.1–0.8 ms after the next send, so "93–113 ms" is the 100 ms pace (M1).
M1 and m1 (no test of a monitor word that moves) carried into NATIVE-CHANGE-ON-APPLE-SEND-ERROR's brief: the routing socket's stamp of the loss, and the test, before its first counted run. Minors m2 to m6 are doc wording (a row name in `docs/`, a second run not named, a miscount "0 of 48" for 24 rounds), for the gathering row.
iPhone (*theory*): a monitor that sees Wi-Fi and cellular, a real second route, `.handover` to cellular, a weak Wi-Fi that keeps its address so no send fails, real round trips, suspension. None of these can be shown on a runner.
Plain words: the run is honest and its numbers check out. Apple's network watcher simply never sees the test machines' fake network cards. The next row should stamp the moment the address really vanished, because the command that removes it takes up to a fifth of a second.
