state: done
started: 2026-12-24 23:47 UTC
heartbeat: 2026-12-24 23:50 UTC
by: AJnvSjHH
outputs: claude/work-ledger a5c16dd79, findings; PR 823 reviewed at d9fb13c86, ready, not merged

## Plan

Decided: whether PR 823's correction of `docs/app/decision.md` (ZERO-RTT-AT-OPEN, f660573ca, d9fb13c86) is ready to merge into `claude/app-options`.
Checks, in order: (1) `git diff` of the row's commits: nothing outside §3, its table row 3, §Owed and the line doc;
(2) each quote found at its pin (`reconnect-0rtt` §(a), `quic-compared.md` §8.1, quinn-proto 0.11.19 `token.rs`, `config/mod.rs`, `config/transport.rs`, `streams/state.rs`);
(3) the token's validity per address read in quinn-proto 0.11.19 source (crates.io tarball);
(4) each number recomputed (33–111 ms, 2–7 %, 49/2 668, 111/1 625, 10 MB, 30 s, two tokens, two weeks, 24 h);
(5) the findings M1, M2, m1, m2, n1 each closed; (6) the line-doc size step on the merged tree onto the target.
Ends "ready to merge: branch, commit" or appends fix rows. Findings in `docs/queue/ZERO-RTT-AT-OPEN-REVIEW/findings.md`.

## Resume

2026-12-24 23:49 UTC: 2026-12-24 23:58 UTC: all checks read (quotes at pins, quinn-proto 0.11.19 token.rs/config, numbers, scope, merged-tree line-doc step green); next: findings.md in the ledger, line doc app.md, done
2026-12-24 23:47 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: no blocker. Ready to merge: `claude/native-transport-decision`, `d9fb13c86` (this row's change; the tip's later commits are other rows'). Not merged, per the brief. Findings: `docs/queue/ZERO-RTT-AT-OPEN-REVIEW/findings.md`.
* Scope: `f660573ca` touches only `decision.md`'s row 3, §3 and §Owed 7; `d9fb13c86` only `docs/lines/app.md`.
* Every quote found at its pin (`reconnect-0rtt` §(a), (d), (e) at `d90d0e217`; `quic-compared.md` §8.1; `network-change.md` §5; `metadata-draft.md`).
* quinn-proto 0.11.19 read: a token is refused when `ip != remote_address.ip()`, past its two weeks or reused (`token.rs:166–180`); `NoneTokenLog` refuses all, so `bloom` is needed; two per server name (`token_memory_cache.rs:42–45`); send window 10 MB (`config/transport.rs:379`).
* Numbers recomputed: 33–111 ms; 1.8–6.8 % (2–7 %); "about 1 s"; one `R` at most half the first byte's `2R` (*theory*).
* Line-doc size step on a scratch merge onto `claude/app-options`: green.
* Minors for the gathering row, no fix row: m1 tokens also end with the server's process (random token key, `with_crypto`, `server.rs:298`); m2 §1's table and "For the owner" still say "two"/"a" server change; n1 §Owed 7's "a Wi-Fi" is a public IP.
Line doc not touched: the output branch is another session's; nothing was built or run.
