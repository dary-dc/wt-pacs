state: done
started: 2026-12-21 14:34 UTC
heartbeat: 2026-12-21 14:41 UTC
by: vQkAoKVA
outputs: claude/work-ledger: findings in docs/queue/NATIVE-MIGRATION-THEORY-REVIEW.md; FIX rows appended; PR 582 not merged

## Plan

Decided by the brief: a blind review of `docs/native/evidence/native-migration.md` (PR 582, `claude/native-migration-theory`
4b5994f84); findings here, nothing merged, no code. Steps, each pushed: (1) read the brief, the file and its read-first
inputs (network-change.md §3-§6 on `claude/network-change-theory`, quic.md, quic-compared.md §4.5/§8.5, WIRE.md);
(2) re-fetch every quoted page and compare verbatim; (3) re-read each quinn/quinn-proto claim at the version Cargo.lock pins;
(4) redo every derivation and band of (d) from the terms; (5) check the protocol (e) against CLAUDE.md §Measurement:
interleaving, where the host saturates, intervention checks first, decision rule fixed, refutations; (6) findings ranked
B (blocker) / M / m / n in `findings.md`; blockers append -FIX and -FIX-REVIEW rows by the review fix loop.
Checked by: each finding names its line, the source or derivation, and the fix.

## Findings

Blind review of PR 582 (`claude/native-migration-theory` 4b5994f84, `docs/native/evidence/native-migration.md`,
`docs/lines/native.md`) against the NATIVE-MIGRATION-THEORY brief and its plan. Documents only; nothing run, no gate (no
code changed). Re-read 2026-12-21 14:40-15:20 UTC: crates.io tarballs `quinn` 0.11.11 (`0c1a41e437b6`), `quinn-proto` 0.11.19
(`0e750cca55fe`), `quinn-udp` 0.5.16 (`af66907df186`), `wtransport` 0.7.2 (`b4273ce3157a`), all matching the lab's
`Cargo.lock` and `scripts/patch_crate.sh`; `rustls` 0.23.46 (`48e13bd8c0e9`, the workspace's lock); RFC 9000 text
(`f88aae47f8b1`); the four Android reference pages and `training/articles/user-data-ids`; AOSP `main` files (the five cited,
each sha256 prefix matching); Apple's eight JSON pages (each sha256 prefix matching). **Four blockers.**

**B1 (derivation: the migration's lower end ignores the server's amplification limit, which §2 itself states).** §4, arm E:
"Between `R + X(f)` and `3R + X(f)`: `R` when the first datagram carries the frame's data". Redone from the pinned code: after
`migrate()` the new path is unvalidated with `total_sent` and `total_recvd` at 0 (`paths.rs:84-85`, `:127-128`), and the server
may send only while `total_recvd * 3 >= total_sent + bytes` (`paths.rs:160`), with one full-MTU datagram allowed on any budget
left (`connection/mod.rs:590-599`). The client's only packet before `R` is its PING (`local_address_changed`, `:3106`), tens of
bytes, so the server sends **one datagram** at `0.5R` and nothing more until the client's PATH_RESPONSE validates the path at
`1.5R` (`:2832-2841`). So `R + X(f)` holds only for an `f` that fits that one datagram (about 1.2 kB); for any frame the
fixtures hold (tens to hundreds of kB) the last byte arrives at **`2R + X(f)` at best** (*derived*), `3R + X(f)` at worst as
written. Consequences, each to correct in place: **E − D1 lies in `[−ΔX, +R − ΔX]`**, not `[−R − ΔX, +R − ΔX]`; at the
reading pace (`f = F`) a quinn migration **ties a reconnect at best and costs up to one `R`**; the E-os band is "D1 to D1 +
0.05–0.11 s", E-err's `+ 0.24–0.62 s`, C0's and the NAT-rebinding row's `[2R, 3R]`; §5.3's refutation interval becomes
`[−R − 0.1 s, +0.1 s]`; the answer in short ("saves at most one round trip and may cost one") and the plain prose ("moving saves
at most one round trip") change with it; and the remark on quic-compared §8.5 ("the saving end of that range") no longer
holds: at this pin §8.5's saving is not reached for a multi-datagram frame. The mobile-to-Wi-Fi row's `[R_w, 3R_w]` likewise.
(network-change.md §4's native-migrating row, "at most `… R + X(F)`", has the same gap; not this row's file: noted for its line.)

**B2 (the decision rule cannot choose migration without refuting the theory, and the state where theory gives migration its
gain is not run on the phone).** §5.3: migration is worth building "if the median of D1 − E-os exceeds both 0.15 s and the
median mobile `R`", while §5.3 refutes §4 when that median is above `R + 0.1 s`. At the measured `R` 49–111 ms the window
between the two is 0.15–0.149 s (empty) to 0.15–0.211 s; after B1 theory puts D1 − E-os at ≤ 0 for the tested state, so the
"migrate" outcome is reachable only by refuting §4. The one gain §4 grants migration, `ΔX` (a half-received frame, a fill
crossing the switch), is run only in the emulator, where §5.2 claims nothing timed; the phone run is asks at the reading pace
only. So the protocol decides "a native reconnect suffices" by construction (CLAUDE.md §Measurement, "choose between
candidates so none loses to its build"). Fix: either add a phone state where `ΔX` is large (a fill, or one ask of a frame
large enough to be mid-transfer at the switch, the switch timed against it) with its own prediction and rule, or state that
the reading-pace run decides only between "migration ties or loses" and "§4 refuted", and that the fill state is owed.

**B3 (the arms' sockets before the switch are not fixed, so the arms differ by more than migration).** §4 says D and E "bind
to a network they chose" after the switch; §5 never says what each arm's socket is bound to before it. If D1, E-os and E-err
start on an unbound socket like C0's, then (§2's own reading, I1/I7's prediction) the route move migrates their connection
passively before their signal: E-os's `rebind` is then a second move, D1's old connection may still deliver, and E-err sees no
send error once mobile is the default (an unbound send routes on, *theory*), so E-err collapses into C0. The brief's question
is how to measure "so that only migration differs". Fix: fix each arm's starting binding (on the phone,
`android_setsocknetwork` to Wi-Fi's `netId` for D1, E-os, E-err, unbound for C0; in the emulator, the source address bound or
an equivalent), predict what a send on a bound socket returns once Wi-Fi's network is gone, and check it by an intervention
(I4 covers the emulator with an unbound socket only).

**B4 (blocks are sequential, not interleaved).** §5.3 runs "a primary block with it 1, a second block with it 0" and decides
"binding to mobile early pays" from block 1's median D1 against block 2's. CLAUDE.md §Measurement's first rule: "Interleave the
variants." Fix: alternate `mobile_data_always_on` across rounds in a seeded order (or ABBA), a settle time after each change
fixed and recorded, the setting logged per round, and the rule computed on those interleaved rounds.

**M1 (a quote cut so that its scope changes).** §3, "send on mobile while Wi-Fi is the default": "the permission of the system
default network is PERMISSION_NONE(0x0), apps can always pass the check here". The comment (`NetworkController.cpp:957-958`,
`bc906a5f18d8`) goes on: "pass the check here **when using the system default network**". Mobile while Wi-Fi is the default
is not the system default network: `ConnectivityService.getNetworkPermission` (`packages/modules/Connectivity`, `main`,
sha256 `2cca74235bee`) returns `INetd.PERMISSION_NETWORK` for a network without `NET_CAPABILITY_FOREGROUND`, which a
background mobile network kept by the always-on setting is (*theory*: not read through its request bookkeeping). The
conclusion may still stand: the Shell package declares `android.permission.CHANGE_NETWORK_STATE` and
`CONNECTIVITY_USE_RESTRICTED_NETWORKS` (`frameworks/base/packages/Shell/AndroidManifest.xml:113`, `:500`, `main`,
`9779778e85fb`), and `PermissionMonitor` grants `PERMISSION_NETWORK` for `CHANGE_NETWORK_STATE` (`:566`, `8167493e3122`).
Fix: quote the comment whole, source the chain above, keep "*theory*: I6". The app column needs the same note
(`CHANGE_NETWORK_STATE`, a normal permission).

**M2 (the dual-stack server resets every move).** §2: "If the new address is IPv4 with the same IP, it keeps the RTT and the
congestion controller"; §4's NAT-rebinding row "the window kept only for IPv4 with the same IP". The product's server binds
`[::]` dual-stack by default (`server/src/transport/server.rs:279-283`), so an IPv4 client's address reaches quinn as an
IPv4-mapped IPv6 address (`quinn-udp` `unix.rs:781-785` decodes `AF_INET6` as `SocketAddr::V6`; no `to_canonical` anywhere in
the three crates), and `remote.is_ipv4()` (`connection/mod.rs:3069`) is false: **every move, a port-only NAT rebinding
included, resets RTT and window on the server as run by default** (*source* for each line; the consequence *theory*: I2 can
check it by printing the path's remote). The phone run's server is "as built", so this applies there. Fix: state it, and
have I2 (or a new check) cover a port-only change on the dual-stack bind.

**m1.** The §4 bands drop `− a` from formulas that carry it: each band is the `a = 0` value, an upper bound; say so.
**m2.** The CLI's arms act on `D_rt`, not `D_os` (§3 says the rule change is the OS's decision already made); the CLI
predictions and the refutation "`S + D_os + 3R + X(F)`" should be in `D_rt`. **m3.** Where the host saturates: the phone run
records the CLI's CPU and the emulator's cores, not the internet host's (the server's process); record it and claim nothing
past it. **m4.** I3 predicts "a full handshake": rustls's std builder keeps a 256-entry session cache
(`server/builder.rs:113`) and sends two tickets, so the fallback is a 1-RTT PSK resumption, no certificate in the server's
flight; the wait is the same `2R`, the bytes are fewer.
**n1.** "returns `Ok(())` for every error but `WouldBlock` and `EMSGSIZE`": EMSGSIZE also returns `Ok(())`, unlogged
(`unix.rs:209-212`); every error but `WouldBlock`. **n2.** The quinn-proto line numbers are the unpatched tarball's; the two
quinn-proto patches add lines at `:222` and `:1685`, so the built file's lines differ past them: say so. **n3.** Four Android
quotes carry a space before a comma or full stop from tag stripping ("`registerDefaultNetworkCallback , this`",
"`onAvailable(Network) .`", "`Network , irrespective`", "`bindProcessToNetwork .`"): the pages have none. **n4.** `rebind`'s
`ConnectionEvent::Rebind` is at `endpoint.rs:263`, not `:262`; the endpoint keeps the old socket as `prev_socket`
(`:256`, polled at `:500-517`), so for a while it still receives on the old path: worth a clause where §2 says what the client
does.

Checked right: every Apple quote and member list (16 members, none on migration); the Android quotes otherwise verbatim; the
AOSP strings, the `MOBILE_DATA_ALWAYS_ON` comment, `0xcafed00d`, the rule priorities 31000 and 16000; RFC 9000's four quotes;
`rebind`, `local_address_changed`, `update_rem_cid`, `remote_may_migrate`, `local_ip: None`, the validation timer, the
PATH_RESPONSE, the ACK gate during validation, `pto_count`; `quic.migration(true)`; 0-RTT refused (`max_early_data_size: 0`,
quinn's note at `crypto/rustls.rs:435-436`), no `fastbloom` in either lock, NEW_TOKEN 0; D1's `2R + X(F)` (the raw-QUIC
mapping's first FoD message rides the first 1-RTT flight, WIRE.md); D0's `R + X(F)` with a token; the network-change §5 terms
(`R` 49–111 ms, `R + X(F)` 0.19–0.40 s, `S + D_wt` 1.5–2.8 s, Wi-Fi 131–303 ms) and the D1 band 0.24–0.51 s; the emulated
`R` 40 and 80 ms inside the measured 33–48 and 49–111 ms; the pre-registration by a session that builds nothing; I1–I7 as
interventions first. The patches touch no line read here (probe-every-space acts only while handshaking).

## Resume

2026-12-21 14:39 UTC: sources re-read: crates (checksums match), RFC 9000, Android pages and AOSP files, Apple JSON; derivations redone. Found: anti-amplification lower bound (E >= 2R for >1 datagram), dual-stack v4-mapped resets, decision rule, blocks not interleaved, arms' starting binding. Next: write findings.md, append FIX rows
2026-12-21 14:34 UTC: claimed, plan pushed; file read (PR 582 at 4b5994f84). Next: sources (crates, pages), derivations, protocol; findings to docs/queue/NATIVE-MIGRATION-THEORY-REVIEW/findings.md
2026-12-21 14:34 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: four blockers, fix loop started (NATIVE-MIGRATION-THEORY-FIX, then -FIX-REVIEW; MIGRATING-CLIENT-DESIGN now waits on the re-review); findings in §Findings above. Reviewed PR 582 at 4b5994f84; documents only, nothing run, nothing merged.
B1: arm E's best case `R + X(f)` ignores the server's amplification limit before validation (one datagram), so for any real frame a quinn migration ties a reconnect at best and costs up to one R; bands, refutation interval and headline change.
B2: the decision rule cannot choose migration without refuting §4, and the state where migration can gain (a half-received frame, a fill) is not run on the phone.
B3: the arms' sockets before the switch are not fixed, so unbound arms migrate passively and E-err collapses into C0.
B4: the always-on blocks run one after the other, not interleaved.
M1: a netd comment quoted without "when using the system default network"; the conclusion probably holds by another sourced path. M2: the default dual-stack server sees IPv4 clients as mapped IPv6, so every move resets RTT and window, port-only included. m1-m4, n1-n4 small.
Checked right: every quote re-fetched (Apple and AOSP sha256 prefixes match; Android verbatim but for spacing), crates match their checksums, 0-RTT refused, D1's 2R + X(F), the measured terms. The line doc on the study's branch is left to the fix row; this row pushed only the ledger.
In plain words: the study reads the library carefully, but it missed one rule: after a move the server may send only one packet until the phone proves its new address. So moving the connection never beats a fresh one for a normal picture, and the planned test could not have picked "move" anyway. The fix row corrects the arithmetic and makes the test able to pick either answer.
