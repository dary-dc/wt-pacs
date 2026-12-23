state: done
started: 2026-12-23 17:43 UTC
heartbeat: 2026-12-23 17:58 UTC
by: Sa4u1Ufy
outputs: claude/shaper-drop-count 713606600, draft PR 767 into claude/wt-start-window-read

## Resume

2026-12-23 17:53 UTC: 713606600 pushed: all page corrections and line doc. Running scripts/gate.sh --quick --brief (log in ledger tree). Next: draft PR into claude/wt-start-window-read, ledger done
2026-12-23 17:52 UTC: 7e1eaf698 pushed: §18-19 in late-quic-start, §16 corrected, rig-limits §3, run.mjs unit, shaper_drops.py+test. Next: fast-link §7 and design.md corrections, line doc, gate --quick, draft PR into claude/wt-start-window-read
2026-12-23 17:50 UTC: Reading done (kernel v6.8 source + run 6 rows): the qdisc drop counts GSO sends; quinn sent at counter time - crossed <= 24 a drop in all 59 visits; quinn lost = dropped packets (median diff 1). Next: §18 in late-quic-start.md, corrections in §16/§17, fast-link §7, design.md, rig-limits §9, run.mjs unit at its line, on claude/shaper-drop-count; scripts /tmp/claude-0/sdc/read2.py
2026-12-23 17:43 UTC: claimed. Next: the brief.

## Result

Read in the kernel's source (v6.8, the same lines on master) and checked on run 6's rows. Nothing was run.
- Answer: on the runners' veth shaper, `tc -s`'s `dropped` counts GSO sends, not packets. The kernel splits a send after the qdisc. `tbf` splits a send only above its 65 536 B `burst`, and quinn's 24-packet send (~35.9 KB) is smaller. The byte FIFO drops the whole send and adds 1. netem counts the same drop again. `Sent … pkt` counts packets. The unit is now named at `lab/fast-link/run.mjs`'s counters line.
- Measured (run 6, 300·40, 60 visits, GitHub ubuntu-24.04, the late-quic-start page §5 fixtures, quinn's 50 ms samples): each dropped send held 17.8–22.9 packets (median 20.6), none over 24. quinn's lost count matches the packets that never crossed (median gap 0–1). §16's ratios above 24 counted up to 3 716 packets the server sent after the counters were read.
- Corrected in place: late-quic-start §16 (359–389.5 sends, was 718–779 packets; 17.8–22.9 a drop, was 18–25), §17. fast-link §7 and transport design.md (364 sends ≈ 6 500–8 300 packets, ~22 %, derived; was "364 packets of ~24 700"). rig-limits §3 gets a note. Every "no drop at the shaper" line stands, because zero is zero. The sent-bytes kernel cell quotes no drop count.
- Bytes sent per byte needed at 300·40 (measured): 1.36 WT, 1.40 WTs, 1.41 WTf. Theory says this is the sender overshooting a 100 ms queue: a real queue of that depth drops about the same bytes, so readers pay it. The existing sent-bytes fix (claude/sent-bytes-fix) already owns it, so no new fix row.
- Not read: whether quinn's bbr reacts differently to 24 packets lost at once than to the same packets lost one by one (needs a per-packet shaper, not run).
- Gate: this container stops at prerequisites (no WASM build, and building it needs installs). The changed files' tests and the comment budget pass locally. gate.yml does not run on this branch, so there is no CI run.
Plain words: the test link counted each lost bundle of about 20 packets as one, so "about 360 lost" meant about 7 400 packets, a quarter of those sent. The over-sending is real, and its fix is already queued.
