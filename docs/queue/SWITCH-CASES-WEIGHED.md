state: done
started: 2026-12-23 16:26 UTC
heartbeat: 2026-12-23 16:39 UTC
by: fBCNK3S4
outputs: claude/switch-cases, da8ba198b, PR 762

## Resume

2026-12-23 16:38 UTC: Pushed a8e13d005: switch-cases.md after both advocates (§6). Next: design.md §First version, docs/lines/native.md, line-doc size check on a scratch merge, draft PR into claude/native-first-version, done.
2026-12-23 16:34 UTC: Pushed 7c1195051: switch-cases.md draft (theory) and switch_cases.py. Next: two advocates (move first, reconnect first) read it; apply findings in §6; design.md §First version; line doc docs/lines/native.md; draft PR into claude/native-first-version.
2026-12-23 16:32 UTC: Pushed 3dac8540d (switch_cases.py, the weights). Sources fetched (RFC 9308/9000/6877, TN2277, Apple IPv6 guide, APNIC shares, ISOC T-Mobile). Next: write docs/native/evidence/switch-cases.md, two advocates, design.md §First version, line doc, draft PR into claude/native-first-version.
2026-12-23 16:26 UTC: Claimed 16:27. Branch claude/switch-cases from origin/claude/native-first-version (377388818), nothing pushed yet. Next: sources for the cases' frequencies (web), then docs/native/evidence/switch-cases.md + a weights script, advocates, design.md §First version, draft PR into claude/native-first-version.
2026-12-23 16:26 UTC: claimed. Next: the brief.

## Result

Done (theory, nothing built or run): docs/native/evidence/switch-cases.md and switch_cases.py on claude/switch-cases at da8ba198b. Draft PR 762 into claude/native-first-version. docs/native/design.md §First version updated.
The cases that always need a reconnect weigh the same in both orders: their frequency does not choose the order. It decides only how often the dial code runs: at every switch in reconnect first, in the rare cases only in move first.
On a switch with a frame owed, the reader's wait ties at the default weights: the move saves 0.000 s on a Wi-Fi-lost wait and 0 on a Wi-Fi-back wait (derived; within SD §4's −0.12 to +0.11 s).
Beyond seven shared parts, the move adds two and make-before-break four. The move has three test paths, pins the server to one address and a balancer that routes by connection ID, and on iOS through Network.framework's QUIC no page read says it moves.
Flips: to the move below about 8 Mbit/s for a 607 kB frame (an ask by offset buys the same saving). To the reconnect when moves fail unseen in over 3.5 % of switches, when a family change is left to the 3 s silence rule, for an iOS client on the system's QUIC, or behind a balancer that routes by address and port.
Checked first: an address-family change can come with Wi-Fi's loss (an IPv4-only home to an IPv6-only carrier without a CLAT for the socket; dual stack to IPv4 only). Dialling the server's IPv4 address and checking the new network before moving turns it into a dial at no extra wait (Android; Apple's half not read).
Frequencies: 2.53 Wi-Fi/mobile switches an hour (one 2016 Android study, abstract only, all hours). Owed frames at a switch, failed moves, family changes and time away are not known. No record holds them; the native client's own record would.
Advocates: one for each order read the page and every finding was applied (§6); the move's advocate leaned moderately to the move, the reconnect's moderately to the reconnect.
Nothing to fix: nothing is built. A deploy's restart costs one dial, which nearby hides.
Gate: this container cannot run it (it stops at the prerequisites: no built WASM client). The comment budget and the line-doc size pass; CI is to be read on the PR.
Owner: the order is yours. Theory gives a tie, so choose by your plans (a balancer, iOS on the system's QUIC, slow links), or let first-version §5's trial, which already has a move arm, measure ΔX first.
