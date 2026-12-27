state: done
started: 2026-12-27 01:15 UTC
heartbeat: 2026-12-27 01:21 UTC
by: i211B3p9
outputs: claude/work-ledger 81830ad73: docs/queue/RELAY-FORWARD-AS-READ-REVIEW/findings.md; fix rows in queue-measure-2026-12-22.md; PR 1017 not merged

## Resume

2026-12-27 01:17 UTC: 01:25 claimed; crate tests 3/3 pass on 1f27e25e1 (/tmp/rv); next: mutants (old read, lock per message), an ask-behind-fill test, rows recomputed, findings.md
2026-12-27 01:15 UTC: claimed. Next: the brief.

## Result

Done 12-27: one blocker, not ready to merge. `claude/relay-forward-as-read` 1f27e25e1 (PR 1017) not merged.
Checked, no finding: crate tests 3 of 3 pass; both mutants redone and fail as stated; protocol 49144fc2d committed 12 s before the first run; rerun 2's numbers recomputed from first-picture.jsonl (tail 8, 13, 4, 12 ms; dial to last byte (a) − (b) mean −26.5 ms); 8 of 8 counted, arms alternating on one emulator in one job; the workflow follows the CI rules; nothing outside the brief changed.
B1 (*measured*, loopback in this container, behaviour only): a frame that lands whole while another is mid-envelope now reaches the page after the other's last byte. On the parent it went first. The server ranks every ask above every fill (`link.rs` `take_ask_priority`; WIRE.md "asks ranked first"), so a reader's jump during a fill waits the rest of the fill frame. *Derived*: up to about 80 ms on rerun 2's runner for dbts_a1's 1.21 MB frames. *Theory*: up to about 0.5 s at 20 Mbit/s. This cost comes on every jump during a fill, while the change saves 25 to 46 ms once per opening.
m1: FoD messages wait behind the same in-flight envelope.
Fix rows appended: RELAY-ASK-BEHIND-FILL-FIX (simplest first: only the session's first stream forwards as it lands) and its review. Findings and probe: docs/queue/RELAY-FORWARD-AS-READ-REVIEW/. The line doc was not touched because the output branch is the author's. The fix row updates it.
In plain words: the relay's change makes the first picture a little faster, but a picture the reader jumps to while the series is still loading can now wait behind the picture in transit. The fix row keeps the gain and removes that wait.
