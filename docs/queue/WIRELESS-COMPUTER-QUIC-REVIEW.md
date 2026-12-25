state: done
started: 2026-12-25 20:54 UTC
heartbeat: 2026-12-25 21:00 UTC
by: BcJdHArM
outputs: claude/work-ledger, docs/queue/WIRELESS-COMPUTER-QUIC-REVIEW/findings.md; PR 898 reviewed, not merged

## Plan

Decided: whether `docs/native/evidence/native-quic-on-wifi.md` (claude/wireless-computer-quic 048c515a2, PR 898) holds as written: ends "ready to merge: branch, commit" (not merged here) or with fix rows.
1. Recompute every derived number (window rates, BDPs, packets and ACKs a second, cores by rate) from its inputs.
2. Re-read the quoted sources at their versions: Chromium 158.0.8127.88 and its QUICHE (window, ACK policy, batching, socket buffer, packet size), quinn-proto 0.11.19 and quinn-udp 0.5.16 (window, ACK threshold, GRO/URO, apple datapath).
3. Check each page on file it cites says what it is cited for (fast-link §7, quic.md §6 N1, tcp-controllers §10, stacks, congestion-controller, native-window-against-browser, CLIENTS.md, ARCHITECTURE.md).
4. Brief coverage: both questions kept apart, every receiver knob at a tag with its arithmetic at 100/300/1000 Mbit/s and 5-40 ms, the laptop events with frequency sourced or "not found", native-window-against-browser's scope.
5. Labels and scope: theory/derived/measured, nothing past the fixtures; the verdict's mechanism actually sized above the bar; the queued cell decides it.
6. design.md §Open 7 and the line doc in step; the line-doc size step on a scratch merge onto claude/release-v0.
Simplest first: a finding only where a claim fails its source or its arithmetic; a blocker only where it moves the verdict or the cell.

## Resume

2026-12-25 20:59 UTC: findings pushed (docs/queue/WIRELESS-COMPUTER-QUIC-REVIEW/findings.md): B1, M1, m1-m4; WIRELESS-COMPUTER-QUIC-FIX and its review appended. Next: ledger.py done --state done.
2026-12-25 20:54 UTC: claimed. Next: the brief.

## Result

Done 12-25: blind review of `docs/native/evidence/native-quic-on-wifi.md` (`claude/wireless-computer-quic` 048c515a2, PR 898). Not ready to merge; not merged. Findings: `docs/queue/WIRELESS-COMPUTER-QUIC-REVIEW/findings.md`. Sources re-read at the page's versions (Chromium 158.0.8127.88, QUICHE 132bfd90, quinn-proto 0.11.19, quinn-udp 0.5.16, the WWW '24 PDF); nothing run.
B1: the WWW '24 "up to 45.2%" is Chrome's QUIC against Chrome's HTTP/2, on Ubuntu 18.04. It is not a browser against a native QUIC client, and the paper's own non-browser QUIC clients lost 7-16 %. Sized from the paper's own rows, the browser-against-native gap is about ×1.7-1.9 (derived, one 2023 desktop), still above the bar. So the verdict's direction holds, but the page's quote, §6, §8 and design.md §Open 7 misstate the source.
M1: in quinn-udp 0.5.16, URO is off by default on Windows ("due to quinn-rs/quinn#2041"). The page says a native client gets it.
m1-m4: quinn's ACK default is cited to the wrong struct. min_ack_delay is cited at Chromium 141, not 158. 0.65 of a core is given where 0.48 was measured. The line doc is 12 652 bytes on a merge with the release.
Every derived number recomputed and every Chromium and quinn constant read; they hold.
Fix rows appended: WIRELESS-COMPUTER-QUIC-FIX and WIRELESS-COMPUTER-QUIC-FIX-REVIEW. The line doc is left to the fix row, because this row writes no output branch.
For the owner: the page's conclusion stands: a laptop gains from a native QUIC only, perhaps, above a gigabit, and the queued test decides it. But the published study it leans on compares QUIC with HTTP/2, not a browser with an app. The fix corrects that sentence and the numbers drawn from it.
