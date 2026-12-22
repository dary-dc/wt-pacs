state: done
started: 2026-12-22 14:32 UTC
heartbeat: 2026-12-22 14:36 UTC
by: dHgVVdwd
outputs: claude/work-ledger e071ad929, docs/queue/STAND-IN-AUDIT/page.md

## Resume

2026-12-22 14:35 UTC: Sources read (defaults.md, transport/design.md, client/design.md at release-v0 aa8e4958e; queue-measure-12-22 results, PHONE-SITTING-PLAN, exact-frames-under-loss, stream-shape §Adopted, tuning.rs). Next: write docs/queue/STAND-IN-AUDIT/page.md in /tmp/wt-ledger (nine cases ranked), push, then ledger.py done.
2026-12-22 14:32 UTC: Claimed 14:32. Reading defaults.md, transport/design.md, client/design.md on claude/release-v0 aa8e4958e and queues measure-12-22, network-change-12-20, release-fixes-12-18; next: write docs/queue/STAND-IN-AUDIT/page.md in /tmp/wt-ledger and push.
2026-12-22 14:32 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: `docs/queue/STAND-IN-AUDIT/page.md` at e071ad929. Read, not run (theory and derived only): defaults.md, transport/design.md, client/design.md at claude/release-v0 aa8e4958e, the last three queues and the evidence pages they cite.
Nine cases ranked, each with what the stand-in lacks, whether theory says it can turn the verdict, and the cheapest real run:
1. `bbr` the shipped default: chosen on five relay forms with random loss; the one real link (phone Wi-Fi) favoured `cubic-restart` 9 of 10. Can turn. Phone pairs, about 1.6 GB (derived).
2. The relay's 100 ms tail-drop queue behind SENT-BYTES's 2.0 packets offered a crossing; JUMP-WAIT's jump timed on a lab page, not the viewer. Can turn (bytes), in part (jump). Server counters in the sitting's viewer cells.
3. KEEP-AHEAD-DEPTH's silence cut at the relay keeps the address; a real switch ends the session. Can turn. Namespaces by address, then the first short sitting.
4-9: UDP reachability from datacenters only; pacing judged with no loss; `decoders` never varied on a phone (no-data run over kept frames); the app relay on a desktop CPU; port change by a quinn client; the keep-ahead order on one relay form (7-9 unlikely to turn).
Findings: F1 the initial window's 12 000 holds only under Cubic: under the default `bbr` quinn's BBR starts at 240 000 B, so T2 is moot as written; F2 transport/design.md and client/design.md §Decided still name `cubic-restart` the default.
Fixtures: the cited pages' own (cloud hosts, headless Chromium, userspace relay or netem, one phone, one home link). No line doc changed: the output is on the ledger only.
Plain words: the server's choice of how hard to push data was picked on a rig that loses packets at random, which favours it; the one real-Wi-Fi test favoured the other choice. A short phone test settles it.
Owner: whether the next phone sitting carries case 1's pairs.
