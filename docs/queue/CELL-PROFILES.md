state: started
started: 2026-12-06 09:37 UTC
heartbeat: 2026-12-06 09:46 UTC
by: zrb42hyr
outputs: `claude/cell-profiles` (from `main`) at `0f3b7d474`: `lab/links/forms.json`, `lab/links/check_forms.py`
## Resume
Claimed 2026-12-06 09:37 UTC. First due row by table order (GROUP-HOLD-LOSS-REVIEW claimed by another session at 09:36; ELEMENT-STEP-REVIEW's input
`claude/us-element` moved 09:34; FMP4-WT-REVIEW not before 09:45). Next: read `link_impair.py` and V0-INVENTORY's transport lines,
gather published mobile/Wi-Fi measurement studies, write the forms.

2026-12-06 09:43 UTC: pushed `0f3b7d474`: five forms (lte, lte-weak, lte-trace, 5g, wifi-weak) in `lab/links/forms.json` and their read-back
`check_forms.py`; `lte` read back exactly (idle 38.7 ms, 50 002 of 50 000 kbit/s, up 18 990 of 19 000, loaded 838 of 839 ms, self-timing
p99 0.22 ms). Sources: `docs/transport/link-profiles.md` and `link-conditions.md` (already sourced, reused), plus read today: Huang et al.
SIGCOMM 2013 (LTE: retransmission median 0.06 %, in-flight > 1 200 KB), Xu et al. SIGCOMM 2020 (5G NSA one-way 21.8 ms, UL 100 Mbit/s,
bursty buffer loss), Das et al. CoNEXT 2017 (Wi-Fi downlink queue tails). Next: the full read-back (`python3 lab/links/check_forms.py`,
TRACES=lab/.traces with Verizon-LTE-short.down fetched as profile_cells.sh does), then `link-profiles.md` §5 and the transport line.

2026-12-06 09:46 UTC: pushed `0ab8469f0`: `docs/transport/link-profiles.md` §5 (the forms, sources quoted, what the relay cannot reach, the read-back),
`docs/transport/design.md`'s line. Raw read-back rows: `docs/queue/CELL-PROFILES/readback.txt`. Running: `scripts/gate.sh --quick
--no-browser`. Next: the gate's result, V0-INVENTORY T2's line, the result.
