state: done
started: 2026-12-22 01:48 UTC
heartbeat: 2026-12-22 01:55 UTC
by: AqdFBXrW
outputs: claude/work-ledger: docs/queue/HTJ2K-TRANSPORTS-PROTOCOL-REVIEW/findings.md; fix row and review appended; PR 603 not merged

## Plan

Decides: whether the pre-registered page (claude/htj2k-transports ff685faad, PR 603) can be run as written, or which fixes come first.
1. Read the page against its brief (queue-measure-2026-12-22.md §HTJ2K-TRANSPORTS-PROTOCOL) and §Reviews' measurement checks that apply before a run: decision and outcomes, predictions and refutations, metric, noise rule, rounds, verdict rule, controller, "published result that makes a cell needless", fixtures and limits, saturation.
2. An advocate per transport (WT, WS, H2, H3 fetch), each in a subagent that wrote none of it: is the arm below its best; what would they change.
3. Check every cited source and repository path the page leans on (stacks.md, h3-fetch.md, aa_rule.py, relay) exists and says what is quoted.
4. Findings: blockers (the run would answer wrongly or an arm is below its best) become a fix row and its review appended to the queue file; minors listed. Not merged (row says so).
Checked by: each finding cites page line and source.

## Resume

2026-12-22 01:50 UTC: 02:10 §2 Liu et al. quotes verified verbatim (arXiv html v3); Sander TMA 2022 host 503, not re-read; stacks.md §6.6 is only on claude/transport-design (link dead on this branch); bbr settable in unshare -rn here. Advocate subagent still running. Next: findings.md
2026-12-22 01:49 UTC: 01:58 plan pushed; page read (ff685faad); advocate subagent running on the code checks; next: verify §2's sources, then findings file docs/queue/HTJ2K-TRANSPORTS-PROTOCOL-REVIEW/findings.md on claude/work-ledger
2026-12-22 01:48 UTC: claimed. Next: the brief.

## Result

1. **Not ready to run; not merged.** Page `claude/htj2k-transports` `ff685faad` (PR 603) reviewed blind, an advocate per transport read against the code: `docs/queue/HTJ2K-TRANSPORTS-PROTOCOL-REVIEW/findings.md`.
2. **B1** check 2's drop log cannot run on `--tun` (`link_impair.py:792-793` refuses it).
3. **B2** one seed per round for every arm can make WT and WT′ meet nearly the same drops (theory), shrinking the A/A spread `aa_rule.py` judges by.
4. **B3** `VOID` past 3× the pilot median drops the stalls the page looks for; they must count against their arm.
5. **B4** outcome B says "a standard server does as well", but the H3 arm is a quinn GET path in this server; split B by arm with its conditions.
6. Minor m1-m8: WS's J band contradicts `websocket.rs:54-61` (an ask waits for the frame in flight, ~×1.8, theory); the build owes byte-range carriers; how kernel `bbr` is set; a refutation clause contradicting H2's G band; JF beside B; aa_rule's labels; loss both ways; `stacks.md` §6.6 only on `claude/transport-design`.
7. Verified: Liu et al. quotes verbatim (arXiv HTML v3); GE arithmetic 1.000 %/3.000 %, 4-packet bursts; Williams order for 5 arms; WT and H3 at their best. Sander et al. not re-read (host 503).
8. HTJ2K-TRANSPORTS-PROTOCOL-FIX and its review appended; HTJ2K-TRANSPORTS-RUN now needs the fix review. Line doc update owed by the fix row (this review pushes nothing to the page's branch).

**For the owner, in plain words:** the plan asks the right question, but four things would bend its answer toward "a tie": a burst check the relay cannot log in this mode, identical random losses that make our own self-comparison look steadier than it is, stalled visits thrown away instead of counted, and an "ordinary server does as well" verdict that could rest on an HTTP/3 path inside our own server. Each is a small edit; the fix row makes them and a second review checks them before any run.
