state: started
started: 2026-12-31 01:32 UTC
heartbeat: 2026-12-31 01:36 UTC
by: wq4YoEzN
outputs: (none yet)

## Plan

Decided by the brief: a blind review of `claude/migration-what-decides-it` at `92784a59c9` (PR 1105), nothing merged.
1. Run first: build `lab/migration`, run the second table's cases and the receive-only cuts as the README says (this container, network namespaces; if refused, say so).
2. Recompute each share (10, 50, 100 ms, download) from `rows/2026-12-31-receives.txt` and compare with the page.
3. Redo one mutant per new case (six) and check each fails; compare with `rows/2026-12-31-mutants.txt`.
4. Check each sentence on quinn (its source at the pinned version), TCP (RFC 9293/6298, the kernel's source) and RFC 9000/9002 quotes verbatim.
5. Page pushed before the first counted run (commit order); nothing outside `lab/` and `docs/`; what could be cut.
6. Findings in `docs/queue/MIGRATION-WHAT-DECIDES-IT-REVIEW/findings.md`; "holds" or one fix row and its review appended to the queue file.

## Resume

2026-12-31 01:36 UTC: 01:45: second table 30/30 pass on rerun; receives rerun 19/24/12/40 (theirs 26/26/13/40, recomputed exact); sources checked: quinn lines hold (one cites the extension's default), TCP counter sentence wrong at its source (rebuild_header). Next: six mutants, then findings.
2026-12-31 01:33 UTC: 01:50: rerun at 92784a59c9 (iproute2 installed): second table 30 of 30 pass, moves-ipv6 not runnable (no IPv6 in kernel). Next: receives rounds 0-3, then mutants, then source checks.
2026-12-31 01:32 UTC: claimed. Next: the brief.

## Result
