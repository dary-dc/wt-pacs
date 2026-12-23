state: done
started: 2026-12-23 16:05 UTC
heartbeat: 2026-12-23 16:08 UTC
by: mzVk1emv
outputs: claude/native-first-version 377388818, PR 753

## Resume

2026-12-23 16:08 UTC: pushed 377388818 on claude/native-first-version (B1, M1, M2, m1-m5); next: scratch merge onto claude/release-v0, line-doc size step, PR 753 body
2026-12-23 16:05 UTC: claimed; editing docs/native/evidence/first-version.md §3 rule 2, §5, §1, §Fixtures on claude/native-first-version (from 389b418df); next: push, scratch-merge line-doc size check
2026-12-23 16:05 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: B1, M1, M2 and m1 to m5 are closed on `claude/native-first-version` `377388818` (PR 753, draft, body updated). This is text only. Nothing was built or run.
* B1(i): §5's build list puts make-before-break's dial off the switch client's event loop (`run.rs` `make_before_break` awaits the handshake inside the `select!` loop that holds the pace tick). Asks go on the old connection until the new one is ready, and due times follow the pace's schedule. §3 rule 2 now says the same.
* B1(ii): B-dead's dead window is now 0.5 s, under the first handshake PTO. Source: quinn-proto 0.11.19, `pto_base` = srtt + 4·rttvar, rttvar = 333/2 ms, so about 1.0 s, doubling after that; crate sha256 `0e750cca55fe`. The arithmetic is derived. The new connection is ready at about `D_rt` + 1.08 s, inside the old path's 2 s. P4 predicts no late frame for make-before-break and, for plain reconnect, the owed frame late in every round by `D_rt` + 0.47 s + φ.
* M1: P4's B-jump gap is `D_rt + 2R + ΔX` ≈ 0.28 s + `D_rt`, from §2. M2: the phase φ is seeded and logged (0 to P in W-read and B-read, 0 to 0.30 s in B-dead). P1's margin: the reconnect arms are late only for φ > 0.33 s − `D_rt`, about 3 % of rounds at 40 ms (derived).
* Checked: the numbers were recomputed from §2. The diff touches §1's row, §3 rule 2, §4's line pointer (m1), §5, §Fixtures and the line doc. design.md is unchanged because no line it holds moved. A scratch merge onto `claude/release-v0` `987a442d2` is clean, and the line-doc size step passes (native.md is 10 802 B). The gate was not run because the change is docs only.
* Limit: B-dead assumes the switch client's initial RTT is quinn-proto's default. `lab/switch-client/src` sets none, and wtransport's own client default was not read. NATIVE-FIRST-VERSION-FIX-REVIEW is next.
For the owner: the planned test could not have told the two reconnect styles apart. Its "dead Wi-Fi" case lasted long enough that quinn's retry timer delayed both of them past the old link's end. The window is now short enough that only plain reconnect suffers. The tool's make-before-break also paused the reader while it dialled, so the build list now fixes that first.
