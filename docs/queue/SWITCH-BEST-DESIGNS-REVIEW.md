state: done
started: 2026-12-23 05:31 UTC
heartbeat: 2026-12-23 05:36 UTC
by: kbtcuixr
outputs: docs/queue/SWITCH-BEST-DESIGNS-REVIEW/findings.md on claude/work-ledger 241d06742; PR 712 not merged

## Plan

Decided: a blind review (§Reviews) of `docs/transport/evidence/switch-designs.md` on `claude/switch-best-designs` (5c03cf15b, PR 712), theory only; nothing runs.
1. Read the page against its brief (six designs, moving's benefits in full, range by switch, warning signs, sitting 3 cells, the smallest emulator run) and against the sources it cites.
2. Recompute every derived number from the numbers on file it quotes; check each citation is verbatim and labelled theory/derived/measured.
3. Two advocates, each from a session that wrote none of it: one for reconnecting, one for moving; each says where its side is below its best on the page.
4. Check the artefact claim (690-693 ms from the committed rows) by recomputing from the rows.
5. Findings as B (blocker), M, m; blockers append a fix row and its review; else "ready to merge: branch, commit". Not merged.
Checked by: each finding cites a line of the page and the source or row that contradicts it.

## Resume

2026-12-23 05:35 UTC: reconnect advocate back: 8 findings (M: §4 ranges, opening ask in URL, tunnel row, ΔX window; m), checked 2 against WIRE/NM; waiting on the move advocate; next: findings.md
2026-12-23 05:34 UTC: links: no new unresolved (3 before, 3 after); scratch merge onto release-v0 d38be878b clean, line docs ≤ 12 288; no CI on 5c03cf15b; next: the advocates' reports, then docs/queue/SWITCH-BEST-DESIGNS-REVIEW/findings.md
2026-12-23 05:33 UTC: §6 item 6 recomputed from runs.tsv: reproduces (690-693 ms); AE medians 58/58, 17/18, 194/184 reproduce; own findings so far: §4 lower bound double-counts R, S1 0.08-0.20 over 20 not 21, §7 rule misquoted; next: advocates' reports, findings.md
2026-12-23 05:31 UTC: plan pushed; reading the page at 5c03cf15b; next: two advocate subagents (reconnect, move) and recompute §6 item 6 from runs.tsv
2026-12-23 05:31 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: blind review of docs/transport/evidence/switch-designs.md at 5c03cf15b (PR 712), two advocates (reconnect, move) from subagents that wrote none of it; nothing run but arithmetic on committed rows. Not merged.
Right (derived, recomputed): §6 item 6's artefact (D1 12/12 at 690-693 ms, E-os 11/11 at 691-693, from runs.tsv) and every AE median the page quotes; admission and keep-alive arithmetic; the brief fully covered.
B1: the derived ranges are wrong in the headline, §1, §3, §4: ΔX adds a whole R where the window stalls 0-63 ms; §4 pairs a small R with a ΔX built on a large one (-0.07 to +0.11 s, not -0.16 to +0.11); M2 taken at its best case; the tunnel row credits moving with what a reconnect that keeps its session also gets; a browser dial ignores the opening ask in the URL. The verdict tightens, but its numbers move.
B2: M3 against this server is ruled out without a source (MM §3 reads quinn's client, not whether its server answers a probe); the headline's "a move loses one round trip to a standby" depends on it.
M1-M5, m1-m4 in docs/queue/SWITCH-BEST-DESIGNS-REVIEW/findings.md. Fix row SWITCH-BEST-DESIGNS-FIX and its review appended (ledger 241d06742).
Gate: check_links no new unresolved; scratch merge onto release-v0 d38be878b clean, line docs within 12 288 bytes; no CI on 5c03cf15b. The line doc is left to the fix row (no output branch here).
Fixtures: the page's own (one phone, one carrier, svc wifi; emulated rows on 4-vCPU runners, behaviour only).
For the owner: the page's conclusion holds, and if anything it gets stronger. Moving instead of reconnecting saves a tenth of a second or less, and what you wait for is the client noticing the switch. But several of its numbers are added up wrong, and one option (probing the new network first against our server) was ruled out without checking. Both are being fixed before it merges. Coordinator: PHONE-SITTING-3-SHEET uses this page's sitting-3 prediction and may want SWITCH-BEST-DESIGNS-FIX-REVIEW among its needs.
