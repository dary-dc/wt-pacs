state: done
started: 2026-12-27 01:34 UTC
heartbeat: 2026-12-27 01:59 UTC
by: HLniERs5
outputs: claude/relay-forward-as-read 6d57653c3, PR 1017 updated; run 52038967489

## Resume

2026-12-27 01:48 UTC: gate stopped at prerequisites (no wasm-pack; log on ledger a229a0cc2); crate tests 4/4; waiting on run 52038967489; next: artifact rows, §Rerun 3, PR 1017 body, done
2026-12-27 01:37 UTC: d7bd9571c pushed (code, evidence Limit, line doc); gate --quick running to /tmp/wt-ledger/docs/queue/RELAY-ASK-BEHIND-FILL-FIX/gate.log; run 52038967489 at 758d42010 in progress; next: its artifact into docs/app/evidence/relay-first-picture/run-52038967489/, §Rerun 3, PR 1017 body
2026-12-27 01:37 UTC: evidence Limit corrected; waiting on run 52038967489 at 758d42010: gh api repos/dary-dc/wt-pacs/actions/runs/52038967489; next: rows into relay-first-picture/run-52038967489/, §Rerun 3, line doc, PR 1017 body
2026-12-27 01:36 UTC: 758d42010 pushed: only the opening envelope as it lands, test an_ask_landing_whole_during_a_fill_reaches_the_page_first (fails with every stream as it lands; parent form fails the two opening tests); the push starts relay-forward-as-read.yml; next: evidence Limit corrected, the run's rows
2026-12-27 01:35 UTC: claimed; on claude/relay-forward-as-read at 1f27e25e1; taking option (1): only the opening stream forwards as it lands; next: code, the ask-behind-fill test, mutants, evidence Limit, rerun relay-forward-as-read.yml
2026-12-27 01:34 UTC: claimed. Next: the brief.

## Result

Done 12-27: the review's B1 and m1 fixed by option (1) on `claude/relay-forward-as-read` (758d42010 code, 3c18c31ad rows, tip after the line doc), PR 1017 updated, not merged.
Option (1) was taken because the gain the relay change bought, measured in rerun 2, is the opening frame only. Option (2) would make the relay read the asks it passes on, and nothing measured needs a jump's frame forwarded as it lands.
Code: only the session's opening envelope goes to the page as it lands. Every later envelope is read whole before it takes the page's socket, as on the parent.
Test `an_ask_landing_whole_during_a_fill_reaches_the_page_first`: it fails with every stream forwarded as it lands (1f27e25e1's form). The whole read for the opening fails the two earlier tests, so both mutants were seen failing. Crate tests 4 of 4 pass.
m1 is answered by the same form: a FoD message can wait only behind the opening frame's rest, once per session.
The evidence's Limit paragraph was corrected in place and dated. §Rerun 3 added.
Rerun 3 (*measured*, run 52038967489, one Android 36 x86_64 emulator on a standard runner, dbts_a1, 4 rounds in the seeded order, 8 of 8 counted, all 56 frames exact):
- Frame 0 reached the page in the millisecond of its last read in every visit.
- The tail was 8, 12, 36 and 10 ms, so the check "under 25 ms in every visit" is refuted in round 3.
- *Derived* from the logs: the 36 ms comes after the relay's last send, with nothing else on the socket for 80 ms. It is the web view's delivery, not the relay's.
- Dial to last byte (a) − (b) came out +202, −182, +161 and +160 ms, both signs; no time is compared across runners.
Gate: scripts/gate.sh stopped at its prerequisites (no wasm-pack in the container; log on work-ledger). Clippy shows no new warning, rustfmt and the line-doc sizes pass, and the comment budget shows only the file that was already over. CI's gate does not run on this PR.
In plain words: a picture the reader jumps to while the series is loading no longer waits behind the picture in transit. The first picture keeps its gain. One visit out of four saw a 36 ms delay inside the web view after the relay had already handed the frame on; that delay is not the relay's.
