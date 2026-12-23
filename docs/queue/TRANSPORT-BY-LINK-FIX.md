state: done
started: 2026-12-23 01:51 UTC
heartbeat: 2026-12-23 01:55 UTC
by: sCh9K7K5
outputs: claude/transport-by-link, c2f93d317, PR 697

## Resume

2026-12-23 01:55 UTC: Page, T6, lines/transport amended at c2f93d317 (pushed); check_links 3 unresolved as before. Next: PR 697 body note, then ledger done.
2026-12-23 01:53 UTC: Claimed; on claude/transport-by-link 2c04503b3: amending transport-by-link.md for B1 (ENT), M1 (race to frame 0), m1-m4, n1-n2; then T6, lines/transport, check_links, PR 697 body.
2026-12-23 01:51 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23. `claude/transport-by-link` c2f93d317, PR 697 (draft, into `claude/fast-link-run`) updated; theory only, no run.
B1: ENT (stacks.md §6.1: WS 0.842, H2-fill 0.847 on a uniform 10 ms reorder at 90 Mbit/s, 2 ms each way) is in §2 with its limits (cut at 42 of 64 visits, unbalanced, five paired rounds; "a property of this jitter model"; the 11-18 build, Chromium 157, the TUN relay). Each "only"/"once" it falsified is corrected in place (§1, §2, §6, §7, design.md T6, lines/transport) and so is rule D's "no row on file".
What sees reordering: no page or system field; the server does. quinn-proto 0.11.19 keeps packet_threshold 3 and time_threshold 9/8 fixed (source, quoted); the kernel adapts tcp_reordering (3 to 300) and RACK's window (its ip-sysctl documentation, quoted; C source not read, because git.kernel.org refused this container).
Verdict kept, with ENT in the table: ENT points to quinn's reorder thresholds, a server setting that reaches every reader, not to a switch. The smallest test gains an ENT-form cell, WT against WS, balanced, on today's build.
M1: a race to frame 0 is costed in §5 (derived). It wins ~135–190 ms on 9 in 10 visits at 300·40 and ties at 1000·40. Each visit costs a second handshake and up to 2.15 MB more. It does not earn its code because its whole gain is WT's slow start, which has its own run.
m1–m4 and n1 fixed; n2 left as "not read", which the finding allows.
Checks: check_links reports the same 3 unresolved paths, none new; the diff touches only the page, T6 and the line's row. Docs only, so gate.sh was not run.
Fixtures: dbts_b1 only; one CI runner model, Chrome 158 (clean) and the userspace relay at up to 90 Mbit/s, Chromium 157 (lossy, ENT, AD); no phone, no radio, no field data.
In plain words: the WebSocket is clearly ahead on two measured links, not one. The second is a simulated office Wi-Fi that shuffles packets, and the likely cause is a setting of our QUIC server, not the link type. So the answer stays: no rule by link. A repeat of that test, and then the setting, comes before any change.
Next: TRANSPORT-BY-LINK-FIX-REVIEW.
