state: done
started: 2026-12-24 22:13 UTC
heartbeat: 2026-12-24 22:16 UTC
by: 36N5wmnG
outputs: claude/native-transport-decision d9fb13c86, PR 823 (draft into claude/app-options), not merged

## Resume

2026-12-24 22:15 UTC: §3, row 3, §Owed 7 corrected at f660573ca on claude/native-transport-decision; next: line doc app.md, line-doc size step on merged tree onto claude/release-v0, PR 823 body note, done
2026-12-24 22:13 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24: `docs/app/decision.md` §3, its table row 3 and §Owed item 7 corrected in place on `claude/native-transport-decision` (f660573ca, line doc d9fb13c86; PR 823, draft into `claude/app-options`, updated; not merged). Nothing built or run.
* M2: the open on an address used before now has its own case: with a token valid for that IP, one `R` for any frame, 33–111 ms on the 12-10 rows' paths (*derived*; `reconnect-0rtt` §(a) "0-RTT request with a token valid for this IP | 1, no cap", *theory*); the old sentence kept as corrected.
* m2: three server changes (early data, `into_0rtt()`, `bloom`, the last the one the open needs); the client's half: ticket (24 h) and tokens (two per server name, single use, two weeks, the issuing IP only; quinn-proto 0.11.19 `token.rs:166–180`, `config/mod.rs:531`, read) both held in memory, so a restarted app holds neither unless it persists both (*theory*).
* What decides it: how often a reader opens on a used address with its stores alive, and one `R`'s share of the open's wait on a phone. No native open is timed on a phone; in theory one `R` is at most half the wait to the first byte (`quic-compared.md` §8.1). "Not now" stands at the open, *provisional* on both; owed as §Owed 7.
* M1: a re-dial on the OS's word with a frame owed is the case 0-RTT addresses; ≈ 0 there (frame > 12 000 B ≫ ≈ 3.3 KB, quiet server, tokens from the lost path).
* m1: a replay's cost is up to the send window (10 MB, quinn's default, read at `config/transport.rs:379`, `streams/state.rs:841–845`) held to the 30 s handshake timeout, no more than any dial on the native ALPN.
* n1: the 2–7 % (the page's current figure, 49 / 2 668, 111 / 1 625) is Wi-Fi lost's; back to Wi-Fi the 251–647 ms wait is not a re-dial's, so no share is given.
Line-doc size step run on the tree merged onto `claude/app-options`: every line doc under 12 288 B; comment budget passes; full gate not run (docs only).
For the owner, in plain words: 0-RTT could save one round trip (a few hundredths of a second to a tenth) when the app is opened again on a network it used recently, whatever the picture's size, but only if the server is changed in three places and the app keeps its "passes" from the last visit, which by default vanish when the app is closed. Nobody has timed how long an open takes on a phone, so we cannot yet say whether that round trip matters; the page keeps "not now" and says it rests on that missing measurement.
