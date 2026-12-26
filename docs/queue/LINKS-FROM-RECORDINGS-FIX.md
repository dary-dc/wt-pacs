state: done
started: 2026-12-26 04:36 UTC
heartbeat: 2026-12-26 05:00 UTC
by: ueskZLSy
outputs: claude/links-from-recordings 0c12a0c78, PR 962 (draft, not merged)

## Resume

2026-12-26 04:43 UTC: 2026-12-26 04:43 UTC: 0c12a0c78 pushed; merged tree onto release-v0: links 3 (as base), comment budget ok, line docs within 12 288, no personal path; local gate stops at the WASM prerequisite (log b7bcc70f7). Next: CI on 0c12a0c78 read, then done
2026-12-26 04:41 UTC: 2026-12-26 04:41 UTC: 12b8b5afb page corrected (B1, B2, m1, m2), line doc 12 288 bytes. Next: merge onto release-v0 in a scratch worktree, gate --brief, CI on PR 962
2026-12-26 04:40 UTC: 2026-12-26 04:40 UTC: 684a07b0e falls_by_change.py (reproduces 14.1 % of 26 943, 45/125, 43/122, 87/380); 53ae39247 pass per bin, mutants fail (rows-mutants-2026-12-26.jsonl), rescore C100 1 of 3. Next: the page corrected in place (B1, B2, m1, m2), design line, line doc, gate
2026-12-26 04:37 UTC: 2026-12-26 04:37 UTC: brief read (plan in it), findings read, branch claude/links-from-recordings at 09bd9a1b3 checked out. Next: fetch.sh, a committed script for B1's base rate over the 16 logs, then relay_check.py pass per bin (B2) with mutants, page corrected
2026-12-26 04:36 UTC: claimed. Next: the brief.

## Result

Done, on `claude/links-from-recordings` (PR 962, draft, not merged): `684a07b0e`, `53ae39247`, `12b8b5afb`, `0c12a0c78`.
B1: `lab/link-recordings/falls_by_change.py` over the 16 driving logs (M): a 2× fall at 14.1 % of 26 943 seconds with no
mode or cell change, 36 % (45/125) after 5G → LTE, 35 % (43/122) after LTE → 5G, 23 % (87/380) after a cell change alone.
The headline, the verdict's row and the plain prose restated: a mode change either way makes a fall ~2.5× likelier, not certain.
B2: `relay_check.py`'s `pass` is now every 100 ms bin within one packet, not VOID, sender at 95 %. Mutants on W3 (M,
`rows-mutants-2026-12-26.jsonl`): arrivals binned 50 ms late fail (worst bin 208), half the opportunities fail; as committed
passes. Existing rows rescored from their fields (D): only C100 changes, 1 of 3 (2 of 3 as registered); ceiling 50–100 Mbit/s stands.
m1: the runs' time corrected to 04:00:47–04:16:11 UTC. m2: the LTE trace renamed `lte-driving-2012`. All dated corrections in place.
Fixtures: this 4-core container, the recordings by `fetch.sh` (hashes matched); nothing timed as a phone's or the lab host's.
Checks on the tree merged --no-ff onto `claude/release-v0`: links 3 unresolved (as the base), comment budget ok, line docs
≤ 12 288 bytes (`transport.md` 12 288), no personal path. The local gate stops at its WASM prerequisite (not built here).
CI on `0c12a0c78`: gate (product), gate (lab), parts, deploy, gate-passed all success.
For the owner: the page said a 5G/LTE switch is not a drop; counted against ordinary seconds, a switch either way makes a
sharp drop about two and a half times as likely. The relay check now checks every tenth of a second; one 100 Mbit/s run
changes, and the conclusion (LTE replays exactly, 5G does not on this machine) does not.
