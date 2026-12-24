state: done
started: 2026-12-24 22:18 UTC
heartbeat: 2026-12-24 23:10 UTC
by: LAjRSf99
outputs: claude/phone-switch-frames-owed f84ca683c, PR 827

## Resume

2026-12-24 23:00 UTC: 2026-12-24 23:00 UTC: emulator run 51681138140 (1cc626e17) at cell O; next: its rows → raw/.../emulator-4, page §7, PR 827 body, done
2026-12-24 22:50 UTC: 2026-12-24 22:50 UTC: cbde7bb73 release-v0 merged in, line doc 12262 B; gate not runnable here (no built wasm); next: emulator run on 1cc626e17 or cbde7bb73 → raw/.../emulator-4, page §7, PR 827 body, done
2026-12-24 22:49 UTC: 2026-12-24 22:49 UTC: 71b2f77d6 emulator run 3 (51678244052) rows and page §7; 1cc626e17 loss spans the address removals; next: emulator run on 1cc626e17+ (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/phone-switch-frames-owed), gate, PR 827 body, done
2026-12-24 22:39 UTC: 2026-12-24 22:39 UTC: waiting on emulator run 51678244052 (6f0446303); next: its rows to docs/client/evidence/raw/frames-owed-at-a-network-loss/emulator-3, page §7, plain prose, PR 827 body, done
2026-12-24 22:29 UTC: 2026-12-24 23:25 UTC: dd0959075 line doc; waiting on emulator run 51678244052 (6f0446303, cell O code as 0bf48f5cd); next: its artifact rows to docs/client/evidence/raw/frames-owed-at-a-network-loss/emulator-3, page §7, plain prose, PR 827 body, done
2026-12-24 22:28 UTC: 2026-12-24 23:15 UTC: 0bf48f5cd page §2-3 amended, README; next: emulator run on 0a7d1ffa0 (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/phone-switch-frames-owed), rows to docs/client/evidence/raw/frames-owed-at-a-network-loss/emulator-3, page §7, plain prose, line doc, PR 827 body, done
2026-12-24 22:27 UTC: 2026-12-24 23:05 UTC: 6f0446303 cell O polled, loss from phone_net, rule 5 as no bytes across the loss (16 mutants killed); 0a7d1ffa0 workflow mutant; next: read emulator run of frames-owed-on-android on this commit (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/phone-switch-frames-owed), page §2-3 amended, README §Cell O
2026-12-24 22:21 UTC: 2026-12-24 22:35 UTC: brief and findings read on claude/phone-switch-frames-owed eff81710d; next: cell O polled from the command, the loss from phone_net's ip -timestamp, rule 5 as a plateau of view.bytes across the loss, tests, page §2-3
2026-12-24 22:18 UTC: claimed. Next: the brief.

## Result

B1, B2 and m1 closed on `claude/phone-switch-frames-owed` `f84ca683c` (draft PR 827 into `claude/release-v0`, its tip merged in at `cbde7bb73`); nothing run on a phone.
* B2: the view polled about every 100 ms from just before the command until Wi-Fi is back (`polls`, each bracketed by this host's ms); nearby's disable at the first picture; the loss read from the phone's events (`phone_net.py`, `ip -timestamp`), from Wi-Fi's first address removal to its last within 1 s, through the nearest clock check (error: that check's half spread, capped by the receipt); each row gives the loss on the steps' clock and its error, the margin (frames decoded ahead), the bytes' return and how long no bytes came.
* B1, the simplest form that bounds: valid only if the last poll surely before the loss and the first surely 0.2 s after it read the same bytes, with frames owed at the first. No rate enters; the named residue (theory) is Chrome holding a frame's last bytes over 0.2 s without handing them over. Removed: `FASTEST_FILL`, `LOSS_AFTER_RETURN_S`, the single read, the window rule.
* m1: tests at both poll bounds; 19 mutants of the new rules each fail a test (measured here).
* Page §2–3 amended in place, dated, before any counted run, with what the rule does to each arm (derived: a valid round needs the old path stopped before the last poll ahead of the loss; on demand no longer rides on a rate's bound).
* Emulator (behaviour only, no times; runs 51678244052 on `6f0446303`, 51681138140 on `1cc626e17`; Android 16 image, Chrome 133): `ip monitor` readable over adb, every round found its loss; nearby valid on the 160-frame series, one round void by bytes across the loss (a fast new path: an error toward void); on demand void, its series having no groups. Rows and the phone's events committed.
* Not run here: `scripts/gate.sh` (no built WASM client in this container); touched suites, comment budget and line-doc size on the merged tree pass.
For the owner: the test now asks the phone itself when its Wi-Fi went and the page ten times a second how many frames it still waits for, and counts a try only if nothing arrived from just before Wi-Fi went to a fifth of a second after, so the frames it waited for were truly still owed. If the phone refuses to show its network events, every try is thrown out and the result says so.
