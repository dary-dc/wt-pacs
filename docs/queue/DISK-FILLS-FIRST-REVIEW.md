state: done
started: 2026-12-23 00:59 UTC
heartbeat: 2026-12-23 01:07 UTC
by: 999n4Sgi
outputs: claude/work-ledger docs/queue/DISK-FILLS-FIRST-REVIEW/ (findings, smoke rows); PR 678 not merged; DISK-FILLS-FIRST-FIX appended

## Plan

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of PR 678, `claude/disk-fills-first` at `1062edaf6` against
`claude/disk-readers`. The work is a theory page plus a script change, nothing timed. Decided: blocker or "ready to merge".
Checked, simplest first: (a) the brief's four questions and its End each answered on the page; (b) every number on
`what-binds-first.md` recomputed from its cited inputs, theory/derived/measured labels right, quotes verbatim against
their sources (quinn's send window, mm/workingset.c, the ADR); (c) the ADR's corrected row against the code
(`read_path.rs`); (d) `run.sh --fills` and `summary.py` read and rerun in a smoke (`bash -n`, a small run if the
release builds here), each new counter mutated; the two pre-existing fixes rerun; (e) nothing outside the brief changed,
the simpler form looked for. Output: `docs/queue/DISK-FILLS-FIRST-REVIEW/findings.md`; blockers append a fix row and its review.

## Resume

2026-12-23 01:05 UTC: 2026-12-23 01:45 UTC: findings pushed (docs/queue/DISK-FILLS-FIRST-REVIEW/findings.md): B1 duplex NIC, B2 volume latency split, B3 crossing vs own table, M1 row 171 uncited. Smoke rerun in /home/user/smoke (run.sh --fills --past-ram, building). Next: smoke section, append DISK-FILLS-FIRST-FIX + review to the queue file, done.
2026-12-23 01:01 UTC: 2026-12-23 01:20 UTC: page's numbers recomputed (all arithmetic holds); quinn and workingset.c quotes verified verbatim. Candidate blockers: B1 full-duplex NIC (no 'twice'), B2 volume's t_lat misread (1.3 ms is a 256 KiB read's total), B3 'under 10% above f*' contradicts own table at 164 kB. Next: run.sh/summary.py diff read, smoke if it builds, findings.md.
2026-12-23 00:59 UTC: claimed. Next: the brief.

## Result

Blind review of PR 678 (`claude/disk-fills-first` at `1062edaf6`): **not ready to merge, four blockers**; findings and smoke rows in `docs/queue/DISK-FILLS-FIRST-REVIEW/` on this branch. Not merged; PR 678 left as is.
Checked: every figure on `what-binds-first.md` recomputed (all follow from their inputs); quinn-proto 0.11.19 and Linux v6.12 `mm/workingset.c` quotes verbatim; measured inputs and code claims against their sources; the page's smoke rerun here (4 vCPU, 16 GiB, virtio ext4, 20 GiB series; exit 0, untimed).
B1: a network card is full duplex, so a shared volume's card does not carry cold bytes "twice": it binds at NIC ÷ L like the rest (500/97/33, not 250/49/17).
B2: the volume's 1.3 / 4.9 ms are whole 256 KiB reads; counting their transfer again makes §2's volume rows wrong. After the burst the read is bandwidth-bound, so four reads at once gain ~nothing there (the page says −45 %).
B3: "above ~60–250 kB, under ~10 % gain" contradicts the page's own table (164 kB gains 20–22 %); by its formula 10 % falls at ~6.5 × f*.
B4: in the rerun, refaults × 4 096 = the device's bytes in every cell with no memory pressure (a series this host wrote refaults on its first read), and "device ÷ served" mixes in the warm asker's cached bytes and each fill's ~3.9 MB unread read-ahead overhang: as scripted the hosts' runs could not answer §4.
M1: row 171 already measured a send-window lever (RSS 9.1 → 4.6 MB a session; fill +0.7–0.9 %), uncited. m1–m4 minor.
Appended DISK-FILLS-FIRST-FIX (no needs, due now) and its review. The line doc is the fix row's (the branch is not this row's).
Plain words: the page's main answer stands — when frames are not already in memory the disk runs out first, long before threads or CPU. But three of its supporting numbers are wrong (the network card's limit is twice what it says; on the cloud volume extra parallel reads do not help after its burst; at today's frame size they help ~20 %, not under 10 %), and the run it adds would have reported every first read as a "read twice", so it could not have shown the waste it was meant to find. The fix corrects the page and the counter before any host time is spent.
