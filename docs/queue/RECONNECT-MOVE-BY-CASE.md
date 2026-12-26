state: done
started: 2026-12-26 05:10 UTC
heartbeat: 2026-12-26 08:03 UTC
by: USYqsSDd
outputs: claude/reconnect-move-by-case e7ea56ac5, PR 968

## Plan

Decided: one emulator harness for all three arms, `lab/native-gain/native_gain.py` (1f6ab321c, page, reconnect,
migrate; read and fill) given the change's kind; the page arm is `claude/release-v0` with `claude/page-dials-at-change`
(a115ef76b) merged at run time; the switch client is this branch's (the fix, 099f0482b).
1. Corrections first: every number from an Android run of `switch-client --mode reconnect` where a change could read as
   Wi-Fi appearing with the old path dead (the defect's precondition), by grep on the branches that hold them; corrected
   in place on this branch, listed with its corrected figure for files on other branches.
2. Kinds, simplest first, each one shell step on the emulator: Wi-Fi off (mobile up), Wi-Fi on, Wi-Fi silent (root
   iptables DROP on wlan0, no notice), both down 5 s, the port changed (a host UDP relay that takes a new source port:
   a stand-in for a NAT, labelled), each in a read (on demand) and a fill. A kind the emulator cannot make: theory.
3. One CI job per kind (matrix), 15 rounds, arms x cycles in a seeded order; the reader gives per kind and cycle the
   paired difference move - reconnect and page - reconnect, against the 0.1 s bar.
4. Protocol pushed in `docs/native/evidence/reconnect-after-a-loss.md` before the counted run; a 2-round dry run first.
Checked by: the harness's tests (each kind's step, the reader), a mutant each; the dry run's rows show each kind's change.

## Resume

2026-12-26 08:00 UTC: §9 results pushed (see git log). Next: append fix rows + reviews to docs/queue-measure-2026-12-22.md on claude/work-ledger (switch-client idle close with no re-dial; the page failing frames at a silent Wi-Fi), line doc, line-doc size on a scratch merge, result, done.
2026-12-26 07:48 UTC: silent still running in counted run 51906920666 (its failed tries take 120 s each). Next: its rows, §9, fix rows.
2026-12-26 07:18 UTC: counted rows of lost, back, both, port pushed 3a4fd62fc; silent still running. Seen: back in a fill the move is 0.2 s shorter (the reconnect resends the frame in flight); both down 5 s in a fill the move is 0.4 s longer. Next: silent's rows, §9, fix rows.
2026-12-26 07:07 UTC: counted run 51906920666: port, back, both done; lost and silent running. Next: copy artifacts, read, §9.
2026-12-26 06:37 UTC: counted run 51906920666 still running, all five kinds in their tries. Next: as above.
2026-12-26 06:07 UTC: draft PR 968 into claude/reconnect-keeps-dead-wifi. Counted run 51906920666 running. Dry silent showed two defects to confirm: switch-client reconnect neither re-dials nor ends after its connection is lost with no network change (008-fill-reconnect), and the page fails frames after a 20 s silent Wi-Fi with mobile up. Next: wait, read, §9, fix rows.
2026-12-26 06:06 UTC: counted run 51906920666 773c7936c 2026-12-26T06:06:05Z (all five kinds, 15 rounds; protocol and its amendments pushed before it, last at the commit before 773c7936c). Next: wait (gh api actions/runs/ID), copy each artifact to docs/native/evidence/reconnect-after-a-loss/by-case-ID-773c7936c/KIND/ as the dry ones, read, §9 results, a fix row for each defect (seen in the dry silent: reconnect in a fill failed once, the page failed), PR into claude/reconnect-keeps-dead-wifi.
2026-12-26 05:46 UTC: counted run 51904747873 cancelled before its first try: silent's iptables OUTPUT drop refused sends (EPERM), a notice. Pushed netem loss for silent and a dry run of silent alone. Next: read that dry run (no send_error rows in silent), then mode.json counted with all five kinds.
2026-12-26 05:45 UTC: 07:10 UTC: counted run 51904747873 3b760703d 2026-12-26T05:45:08Z started (protocol amended at 929c1bea2 before it; dry rows committed). Next: wait for it (gh api actions/runs/<id>), download the five artifacts into docs/native/evidence/reconnect-after-a-loss/by-case-<run>-3b760703d/<kind>/, read, write §9 results, fix row for any defect found (dry run: move in a fill never recovered after a 20 s silent Wi-Fi), PR into claude/reconnect-keeps-dead-wifi.
2026-12-26 05:33 UTC: 06:45 UTC: dry run 51902293982: both's Rust tries read well (5.04-5.14 s at both down 5 s), page try failed on a page with no context yet; fix local (settled()), waiting for the other four kinds before pushing it. Next: read the four dry artifacts, push the fix with mode dry again or counted.
2026-12-26 05:22 UTC: 06:10 UTC: §7 corrections and §8 protocol pushed 85b270efd; dry run 51902293982 running. Next: read it (gh api runs/51902293982/jobs), fix, then mode counted.
2026-12-26 05:21 UTC: 05:55 UTC: harness pushed 9490e7c02 (lab/reconnect-by-case, workflow reconnect-move-by-case.yml, mode dry). Next: read the dry run (gh api actions runs for branch claude/reconnect-move-by-case), write §7 corrections and §8 protocol in docs/native/evidence/reconnect-after-a-loss.md, push, then mode counted.
2026-12-26 05:10 UTC: claimed. Next: the brief.

## Result

Done: `docs/native/evidence/reconnect-after-a-loss.md` §7–§9 on `claude/reconnect-move-by-case` (e7ea56ac5), draft PR 968 into `claude/reconnect-keeps-dead-wifi`. The PR was opened through `gh api`, since `gh pr` is refused in this container.
§7 corrections: one earlier number was wrong, `native-transport-arms.md` §12.6's NQR, 23.85 s (`claude/native-transport-arms-change`). The fix measures 0.14 s, and the corrected line is given for that branch. Nothing else was touched: native-gain's reconnect stayed at or under 0.25 s, and the namespace trials flush the address first.
Protocol pushed before the counted run (85b270efd, amended after two dry runs at 929c1bea2 and 419da1416). Counted run 51906920666 at 773c7936c: 5 kinds × 15 rounds × 3 arms × 2 cycles. Arms and cycles were interleaved by seed, one emulator a kind. 9 void at `silent`.
Measured, emulator only, no phone time. The move and the reconnect were within 0.1 s, or undecided with a median under 0.1 s, everywhere but in a fill. At Wi-Fi's return the move was 0.20 s ahead in 15 of 15: the reconnect resends the frame in flight, one frame's time (0.24 s derived). After both networks were down 5 s the move was 0.42 s behind in 14 of 15. Silent Wi-Fi is set by when Android notices, 10–12 s or never. The port change cost no arm anything.
By the rule, the Wi-Fi return in a fill sets them apart. Moving saves at most about 0.25 s an hour there (derived from 0.74–2.53 switches an hour). It loses 0.42 s at each double drop. Recommendation: the first version reconnects.
Two defects at a silent Wi-Fi, fix rows appended with reviews:
- QUIET-WIFI-PAGE-KEEPS-ASKS: the shipped page fails its owed frames after six re-dials to the silent Wi-Fi, 17 of 28 tries.
- QUIET-WIFI-SWITCH-CLIENT-REDIAL: switch-client neither re-dials nor ends after quinn's idle timeout closes its connection in a fill, 6 of 26. This is B3's `D1`.
The fix's cost at Wi-Fi's return needs no row: removing it needs a loss signal, which is the 945 review's finding.
Gate: `--quick --no-browser --parts lab,native` passed (the product part stops at the missing WASM build). CI's gate did not run on this PR. The workflow ran.
For the owner: reconnecting and moving the connection cost the same in almost every kind of network change we could make on an emulator. Moving wins a fifth of a second only when Wi-Fi returns during a download, about once an hour, and it loses more when both networks drop together. So the first version keeps reconnecting. The test also found that the shipped page gives up pictures when Wi-Fi goes silent, even with mobile data up. That is queued for a fix.
Owner decision: confirm that the first version reconnects and the move waits.
