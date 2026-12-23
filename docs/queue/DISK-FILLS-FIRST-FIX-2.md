state: done
started: 2026-12-23 07:25 UTC
heartbeat: 2026-12-23 07:26 UTC
by: tPqdMKDd
outputs: claude/disk-fills-first, afa040b2c, PR 678

## Resume

2026-12-23 07:26 UTC: afa040b2c on claude/disk-fills-first: B1 (§3 quote, 103 Mbit/s RSS, limits) and m1 (read twice's baseline clause) done; next: gate line-doc step, PR 678 body note, ledger.py done
2026-12-23 07:25 UTC: claimed. Next: the brief.

## Result

B1 and m1 closed on `claude/disk-fills-first` afa040b2c (PR 678 updated), docs only, nothing rerun.
B1: `what-binds-first.md` §3 *Measured beside it* now quotes `link-conditions.md` §ASKAHEAD verbatim, each found at its
line on the branch: "+0.7–1.4 % at 18 Mbit/s behind 360 and 800 ms FIFOs, and +5–11 % at 103 Mbit/s behind 20 ms and
CoDel" (288), "a fill 30–210 ms longer" (297), 174 of 320 runs `VOID` (250), 309 Mbit/s past that host (252); RSS at
103 Mbit/s beside 18's (9.4 → 6.0, 9.4 → 6.7, 9.5 → 7.2, 9.7 → 7.9 where the window binds); the old "+0.7 to +0.9 %"
struck with a dated note.
Corrected figure (measured, row 171, one 4-core host, Chromium, a 13.6 MB series), superseding the M1 line of
`DISK-FILLS-FIRST-FIX.md`'s Result: a smaller send window makes the fill +0.7–1.4 % longer at 18 Mbit/s and +5–11 %
at 103 Mbit/s, 30–210 ms, for 1.5–4.5 MB less server memory a session.
m1: §What the runs add says read twice is 1.0 by construction at the fewest-sessions cell (the baseline, not a result)
and that a reading under 1 means the kernel shrank its advice (§4 item 4).
Checked: the ADR quotes no fill cost (unchanged); line-doc size step passes on the merged tree (`claude/disk-readers`
an ancestor); the rest of the gate stops at its prerequisites (no WASM build in this container), as the earlier rows'.
For the owner: the earlier page said shrinking the send window costs the fill under 1 %; at the 103 Mbit/s link the
page is built on, it costs 5–11 %. The trade-off stands, but is about ten times dearer there than the page said.
