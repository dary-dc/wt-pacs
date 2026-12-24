state: done
started: 2026-12-24 22:44 UTC
heartbeat: 2026-12-24 22:48 UTC
by: CaoGCzw6
outputs: claude/native-transport-decision fe084e836 (line doc d79ad93ed), PR 823 updated; SIMPLIFY-NOW brief at claude/work-ledger 2ad4076aa

## Resume

2026-12-24 22:47 UTC: §7 corrected at fe084e836 on claude/native-transport-decision. Next: SIMPLIFY-NOW's brief and row in docs/queue-measure-2026-12-22.md to match, in /tmp/wt-ledger; then line doc, size check on scratch merge into claude/app-options, PR 823 body.
2026-12-24 22:46 UTC: Read at d9fb13c86 (code = a241c0f99): B1 (a), since frames-over-http3.md's smallest trial and network-change.md §6 m3 still ask for change=recycle; found also: end_stream is sent by lab/proposals/r3_arm.sh (the wake before Lossless, owed on a phone), and safari-session.md measured Safari stalls (by frames on macOS 15). Next: edit decision.md §7 on claude/native-transport-decision, push, then SIMPLIFY-NOW's brief on the ledger.
2026-12-24 22:44 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/decision.md` §7 corrected in place, dated, on `claude/native-transport-decision` at `fe084e836` (line doc `d79ad93ed`); PR 823's body updated; SIMPLIFY-NOW's brief changed to match on `claude/work-ledger` at `2ad4076aa`. Read with `git grep` at `d9fb13c86`, whose code is the same as `a241c0f99`'s. Nothing built or run.
B1 (a): `recycle()`/`startRecycle()` stay for `cfg.networkChange`'s `"recycle"` arm. Only the byte trigger, its `consumer.js` key, the lab page's `recycle=N`, both clauses (`aSessionNearItsBudgetIsReplaced` and also `aRecycledSessionTakesTheOwedAsk`) and `--stall-after-bytes` go now. (b) is ruled out because two owed runs still ask for the arm: `frames-over-http3.md`'s smallest trial (`built&change=recycle`) and `network-change.md` §6 measurement 3.
M1, M2, M3, m1: each list named in the table; the "contract suite" clause corrected (it fakes the server).
Found past the findings (*read*): (1) `end_stream` has a lab sender, the wake before *Lossless* (`lab/proposals/r3_arm.sh:24`), whose phone run is owed. Its "when" moves from **now** to that run, or to the owner dropping the wake; SIMPLIFY-NOW no longer removes it. (2) "not reproduced" was out of date: `safari-session.md` measured Safari stalls on macOS, on macOS 15 after 7 frames whatever their size, which no byte trigger prevents. (3) The server's own test fixtures set `opening_ask: false` (`server.rs:626`, `844`).
Checked: line doc 3 929 bytes on a scratch merge into `claude/app-options`, under 12 288; comment budget green. The gate was not run, since the change is docs only.
For the owner, in plain words: the list of what can go now is shorter by one. The message that stops a fill stays until the radio-wake trial on a phone is run or dropped. The session swap stays, because the network-change trials use it. Only its byte-count trigger goes, and the Safari runs show that trigger would not have prevented the stall seen on macOS 15. Removing anything still waits for your yes.
