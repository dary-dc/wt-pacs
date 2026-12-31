state: done
started: 2026-12-31 22:07 UTC
heartbeat: 2026-12-31 22:14 UTC
by: JYZV4BVP
outputs: claude/work-ledger d445909d57 findings; reviewed claude/link-data-audit d19da30fd2, PR 1106

## Resume

2026-12-31 22:12 UTC: reruns byte-identical; P90_MS matches out-atlas p90 (half-up); 18 sensitivity cells and B1 lows (80.9, 94.8, 37.5) recomputed; next: page diff b56cc74d34..3b6e997de8, m1-m4 against sources
2026-12-31 22:09 UTC: pins checked (3 files OK); rerunning by_place.py on claude/link-data-audit d19da30fd2 in /tmp/claude-0/lda; next: compare outputs, P90 against out-atlas, B1 cells vs sensitivity-out, m1-m4, diff scope
2026-12-31 22:07 UTC: claimed. Next: the brief.

## Result

Holds. Blind review of the fix on claude/link-data-audit d19da30fd2 (PR 1106) and the ledger page at 3b6e997de8.
by_place.py and --options rerun on freshly fetched pinned files: byte-identical to the committed outputs; the outputs
only gain 54 p90 lines each. All 27 P90_MS values are out-atlas.txt's pair p90 rounded half up (PY from probes).
B1: all 18 cells of sensitivity-out.txt equal the new outputs; lows recompute 89.1 % (median), 80.9 % (p90), 94.8 %
(Sao Paulo, either); 4 MiB 70.6 / 37.5 %. m1-m4 each closed against §3, sensitivity-out.txt and the arithmetic.
Nothing outside the brief changed; CI on d19da30fd2 green (gate product, lab, parts, deploy). Not merged.
Minors for the gathering row, no fix row: n1 "38-85 % in thirteen" is twelve cells (the 13th is 89.5 %);
n2 the uplink's 1.27 s is 1.26 at the stated m = 26 ms; n3 (older) UY-Ashburn fixed 4 MiB cell 34 for 0.345.
Fixtures: Ookla 2026 Q3 tile means (not tests), one day of RIPE Atlas datacenter pings, no phone, no loss.
No line doc edited: the output branch is the fix's, not this row's.
Findings: docs/queue/LINKS-BY-WHERE-THE-SERVER-IS-FIX-REVIEW/findings.md (with cells.py, chk.py and their outputs).
