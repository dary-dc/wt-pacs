state: done
started: 2026-12-21 15:44 UTC
heartbeat: 2026-12-21 15:50 UTC
by: wPSHvbim
outputs: claude/native-migration-theory 18a08d1a4, PR 582

## Changes

Each finding of `docs/queue/NATIVE-MIGRATION-THEORY-REVIEW.md` §Findings against its change in
`docs/native/evidence/native-migration.md` (`claude/native-migration-theory` 923e1f1f5, 18a08d1a4; `git diff 4b5994f84..`):

* B1: §2 new bullet "Before validation the server sends one datagram" (paths.rs:84–85, :127–128, :160; mod.rs:590–599, :2832–2841); §4 E's cost `[2R, 3R] + X(f)`, `R + X(f)` only within one datagram; E − D1 in `[−ΔX, +R − ΔX]`; the §8.5 remark rewritten; the per-switch table's E, E-err, C0, NAT and mobile-to-Wi-Fi cells; bands E-os "D1 to D1 + 0.05–0.11 s", E-err and C0 `+ 0.24–0.62 s`; §5.3 refutation `[−R − 0.1 s, +0.1 s]`; the answer in short; the plain prose.
* B2: §5.3 a *fill* state on the phone (Wi-Fi lost, the switch sent when the middle frame's first byte lands), its statistic, `ΔX̂` from D1's bytes received twice, its prediction `[ΔX̂ − R, ΔX̂]` and its rule; the pace state restated as "ties or loses" against "§4 refuted".
* B3: §4 the socket before the switch fixed per arm (C0 unbound; D1, E-os, E-err bound by `netId` on the phone, by address in the emulator); the bound send's `ENETUNREACH` predicted from netd's rules (RouteController.cpp:825, :1143; .h:85; sha256 b0f702dd6976, 98cad8dbb9c0) and Linux v6.12 (fib_rules.c:121–122; route.c:2649, :2686–2689); new I8 on the phone; I4 rewritten for the bound address; §5.2/§5.3 bindings.
* B4: §5.3 four conditions interleaved in seeded blocks of four, a settle (dumpsys state, at most 60 s, then 10 s), presence logged per round, rules grouped by presence.
* M1: §3 the netd comment quoted whole (NetworkController.cpp:956–958); ConnectivityService getNetworkPermission (:10351–10359), the Shell manifest (:113), PermissionMonitor (:339–340, :565–566); still *theory*: I6; the app column's `CHANGE_NETWORK_STATE`.
* M2: §2 the dual-stack bullet (server.rs:279–283, quinn-udp unix.rs:781–785, mod.rs:3069); I2 on both binds with a port-only change; the NAT row; §5.2's server on its dual-stack default.
* m1: §4 bands' `a = 0` sentence. m2: §4 terms, `D_rt` for the CLI; §5.3's refutation in `D_rt`. m3: §5.3 the internet host's CPU recorded, 80 % per core. m4: I3's fallback a 1-RTT resumption (rustls builder.rs:113, :123).
* n1: §2 EMSGSIZE also `Ok(())` (:209–212). n2: §2 line-number note. n3: four Android quotes' spaces removed. n4: §2 `:263`, `prev_socket` (:256, :500–517).

Not changed: network-change.md's native-migrating row has the same gap (noted in `docs/lines/native.md`). `scripts/check_links.py`: 5 unresolved, the same 5 before and after (two are `lab/switch-client/`, on `claude/native-migration-cli`).

## Resume

2026-12-21 15:49 UTC: 2026-12-21 16:50 UTC: all findings fixed at 18a08d1a4 (923e1f1f5, 18a08d1a4) on claude/native-migration-theory; line doc updated. Next: PR 582 body note, findings map in status file, done.
2026-12-21 15:48 UTC: 2026-12-21 16:25 UTC: §1-§4 fixed (B1, B3 theory, M1, M2, m1, m2, n1-n4) at 923e1f1f5 on claude/native-migration-theory. Next: §5 (B2 fill state on the phone and rule, B3/M2 interventions I8/I2, B4 interleaving, m2 D_rt, m3, m4), plain prose, line doc, check_links, PR 582 body.
2026-12-21 15:46 UTC: 2026-12-21 16:05 UTC: sources re-checked (quinn-proto paths.rs:160, mod.rs:590-599, :3069; quinn-udp unix.rs:209-212, :781-785; quinn endpoint.rs:256/:263; rustls builder.rs:113; netd NetworkController.cpp:957-958, RouteController rules, ConnectivityService getNetworkPermission, Shell manifest, PermissionMonitor; Linux v6.12 route.c:2649/2686-2689, fib_rules.c:121-122). Next: edit docs/native/evidence/native-migration.md on claude/native-migration-theory per B1-B4, M1, M2, m1-m4, n1-n4; push; PR 582 body.
2026-12-21 15:44 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: all review findings closed in place on `claude/native-migration-theory` (923e1f1f5, 18a08d1a4; PR 582 body updated, not merged); each change against its finding in §Changes. Documents only, nothing run.
B1: arm E's cost redone under the server's amplification limit (one datagram before validation): `[2R, 3R] + X(f)` for any frame over one datagram, E − D1 in `[−ΔX, +R − ΔX]`; bands, refutation, the answer in short, the §8.5 remark and the plain prose with it (*derived*).
B2: a fill state on the phone (the switch sent mid-fill) with its prediction `[ΔX̂ − R, ΔX̂]` and the rule that can choose migration; the reading-pace state now decides only "ties or loses" against "§4 refuted".
B3: each arm's socket fixed before the switch (C0 unbound; the others bound by `netId` on the phone, by address in the emulator); a bound send after the teardown predicted `ENETUNREACH` from netd's rules and the kernel (*theory*), checked by a new I8.
B4: the always-on setting interleaved in seeded blocks with a settle; rules grouped by mobile's observed presence.
M1, M2, m1–m4, n1–n4 as the review gave them (netd chain sourced, still *theory* until I6; the dual-stack reset stated, I2 extended).
Fixtures: sources only (crates.io tarballs, AOSP `main`, Linux v6.12), no run; check_links: the same 5 unresolved before and after.
Owed elsewhere: the switch client binds by source address, so the phone's `netId` binding (I8) is the CLI line's; network-change.md's native-migrating row carries the same gap.
In plain words: after a move the server may send the phone one small packet until the phone proves its new address, which takes as long as a new connection; so moving ties or loses for a normal picture and can only win on a half-downloaded one. The test now runs such a download, pins each way to its network so only the move differs, and alternates the "mobile data always on" setting round by round.
