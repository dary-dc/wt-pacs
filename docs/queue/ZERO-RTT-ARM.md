state: done
started: 2026-12-24 20:57 UTC
heartbeat: 2026-12-24 20:58 UTC
by: nQ1S45j3
outputs: verdict in status file; nothing built (decision.md §3 at 985f1eb9a, PR 823)

## Resume

2026-12-24 20:57 UTC: claimed. Next: the brief.

## Result

**Verdict: no 0-RTT arm for N; nothing built** (plan step (1)). `docs/app/decision.md` §3 on `claude/native-transport-decision` at `985f1eb9a` (PR 823), which its review (`docs/queue/NATIVE-TRANSPORT-DECISION-REVIEW/findings.md`) leaves unchanged (B1, B2 and the minors touch §§1, 4, 6, not §3), says verbatim:
"**What is left once the connection migrates.** None: a moved connection is not a new one. With a ready connection on the other network, none either: the dial ended before the ask (there §(e), *theory*)."
Its source, `reconnect-0rtt` §(e) at `d90d0e217` (PR 588), quoted: "| native QUIC migrating | not a new connection: 0 | 0 | 0 |" and "for a native reconnect it is worth little on a quiet server and one or two round trips on a busy one, which is not by itself a reason to prefer reconnecting over migrating."
Where 0-RTT is left anything, a native re-dial on a quiet server: ≈ 0 for the phone's frames (first frame > 12 000 B ≫ the ≈ 3.3 KB unvalidated budget), one `R` (2–8 % of the re-dial's 1.43–2.65 s) only with an address token or past half the admission bound (*derived*, not measured; the band is from the 2026-12-10 phone rows, a quiet server). N's direction migrates or dials ahead on the OS event, so neither case is N's.
Replay: answered on paper for reads only (§3: "a replay costs a disk read and at most three times its bytes"; *theory*), but not reached, since the value condition already ends the row.
Nothing is to be done about "the server refuses 0-RTT": that refusal costs N nothing by the above, and the three server changes it would need (early data in tickets, `into_0rtt()` on the native ALPN, the `bloom` feature) earn nothing to keep. Refuted, and the arm worth building, if the phone's reconnects run past half the admission bound often (decision §3's own refuter): unmeasured.
Fixtures: none run; every number is the decision page's or `reconnect-0rtt`'s, from desktop/lab arithmetic on the 12-10 phone rows. No output branch, PR or line-doc change (nothing built). ZERO-RTT-ARM-REVIEW checks this reading.
For the owner, in plain words: 0-RTT lets a phone that reconnects send its first ask without waiting a round trip. The app we are heading for does not reconnect when the network changes; it moves the same connection, or has the next one ready before it is needed, so there is no wait for 0-RTT to remove. Turning it on would mean three server changes and a replay question to keep answered, for nothing the reader would feel. Only if phones turn out to reconnect to a busy server often would it be worth revisiting.
