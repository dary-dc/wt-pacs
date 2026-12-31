state: done
started: 2026-12-31 01:32 UTC
heartbeat: 2026-12-31 01:39 UTC
by: wq4YoEzN
outputs: claude/work-ledger, a7aece1390, findings.md; no PR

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

Blind review of `claude/migration-what-decides-it` at `92784a59c9` (PR 1105); fixture: another cloud container, no IPv6, veth, debug build, behaviour only.
Rerun: second table 30 of 30 pass (`moves-ipv6` not runnable here either); receives 19/24/12/40 of 40 against the page's 26/26/13/40, which recompute exactly from its rows; pooled 120 moves where 100 predicted (2.7 SD), the 10 ms excess not repeated.
Six own mutants, 18 of 18 runs fail; qlog packet numbers recompute; predictions pushed (`7e35c6c3bf`) before the rows; nothing outside `lab/` and `docs/`.
B1: TCP's counter misread at its source: a retransmission is refused in `rebuild_header` (`tcp_output.c:3522`), uncounted; `IpOutNoRoutes` counts the new writes. The mutant with the address kept shows retransmissions leaving over `lte` (5 packets), closing §7's untried branch.
B2: the keep-alive figure does not reach `docs/native/design.md` (the 15 s ping; §Open 2's "neither", "none run"): an idle reader may wait up to about 15 s (derived).
m1–m5 (a quinn citation to the extension's default, a dangling §13.3, cut phases random, the 10 ms fit, the return's timestamp); cut: two tiny gz files.
MIGRATION-WHAT-DECIDES-IT-FIX and its review appended. Findings and raw rows: `docs/queue/MIGRATION-WHAT-DECIDES-IT-REVIEW/`.
For the owner: the test holds up when rerun and broken on purpose; the TCP explanation names the wrong kernel path, and the lesson (a reading app waits as long as its keep-alive, 15 s in ours) must be written beside our native client's choice.
