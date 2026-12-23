state: done
started: 2026-12-23 17:54 UTC
heartbeat: 2026-12-23 17:56 UTC
by: ZzCrYD3p
outputs: claude/ideal-protocol e4cbc572e, PR 763 updated, not merged

## Resume

2026-12-23 17:56 UTC: done: e4cbc572e on claude/ideal-protocol (B1, m1-m3, line doc); scratch merge onto release-v0 clean, links 3 unresolved as base, line docs within 12 288 B; next: ledger.py done
2026-12-23 17:54 UTC: claimed. Next: the brief.

## Result

Done: `docs/design/protocol.md` edited in place on `claude/ideal-protocol` at `e4cbc572e` (PR 763 updated, not merged); nothing built or run.
B1: §4's bytes bullet now states the upper bound as equal under the `askDepth` cap C and B carry: at most 4 stale frames a jump under A, B and C, up to 1 + 4/65 ≈ 1.06 at a 65-frame window of equal frames (derived); 1.00 for all on `dbts_a1` kept. C's and B's gain over A is only the asks A's server holds unwritten when a jump lands: about the frame being read, since today's server reads then writes and the write returns once the transport takes the bytes, up to 6 MiB of credit (theory, read from `server/README.md` §The loop and `link.rs`; not measured); zero when the link binds. "1.046 against 1.00" removed. Carried to the one-screen recommendation and the owner's paragraph ("saves at most about the one frame it is reading"); the table row's wording holds and is unchanged.
m1: B's bytes recomputed from §2's form with the 4 B length: 47–49 B (48 at `dir` −1, 49 at a four-digit `at`), 63–65 with `have` `[[0,55]]` (derived), in the one-screen table, §4's cell and B's advocate; C's advocate's "`mix` costs 15–45 B over B" follows to 25–55 B (derived from 74–102 against 47–49).
m2: "the second scheme" now names the ADR's second argument, quoted ("second, competing"). m3: §4 *Latency* says A waits behind the unwritten old asks and C and B pass them.
Line doc `docs/lines/transport.md` entry updated (12 283 B).
Checked: scratch merge onto `claude/release-v0` clean; `scripts/check_links.py` 3 unresolved, the base's 3; every line doc within 12 288 B. Gate not run: docs only.
Fixtures and limits: no fixture run; the 65-frame window of equal frames is a derived example; `dbts_a1` is one DBT volume; the saving is theory from reading the server, not measured.
For the owner: the earlier page said the new messages save stale bytes after a jump (1.046 against 1.00). Once the server is limited to writing as far ahead as the browser asks today, which the proposal needs anyway, the worst case is the same for all options; the real saving is about the one frame the server is reading when the reader jumps, near zero today. The case for C rests on fewer messages and simpler code, not on bytes.
IDEAL-PROTOCOL-FIX-2-REVIEW is next.
