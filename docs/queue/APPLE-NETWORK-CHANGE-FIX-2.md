state: done
started: 2026-12-23 04:26 UTC
heartbeat: 2026-12-23 04:27 UTC
by: nQum4CJi
outputs: claude/apple-network-change, 6529c618a, PR 680

## Resume

2026-12-23 04:27 UTC: n1, n2 corrected in place at 6529c618a on claude/apple-network-change (PR 680); next: ledger.py done
2026-12-23 04:26 UTC: claimed. Next: the brief.

## Result

Done on `claude/apple-network-change` at `6529c618a` (PR 680 updated; base `6cc8d62a2`), one file: `docs/transport/evidence/apple-network-change.md`, each change in place with a dated *(Corrected 2026-12-23 ...)* note.
* n1: §5 *What would strengthen it* now reads "on an iPhone, a close at the first send into a loss that keeps the address, or a close with nothing sent", as the findings word it.
* n2: the `quiet` results now give `macos-15`'s six `session closed by peer` and `macos-26`'s six `session ended err=stream reset by peer`, each at the page's own close, none `timed out`. Measured from the committed rows, `grep -c` on `lab/apple-network-change/rows/quiet-51212532825/<runner>/server.log`: macos-15 6 / 0 / 0, macos-26 0 / 6 / 0 (closed by peer / stream reset by peer / timed out).
Checks: `scripts/check_links.py` 3 unresolved, none in this page or new (all in `docs/cloud-queue.md`); comment budget ok. No run. Line doc not touched: the brief says no other file.
Fixtures and limits: unchanged from the page (Safari 27.2 on two macOS runners, run 51212532825, 12 rounds a runner).
For the owner: two wording slips on the Apple network-change page are fixed. Neither moves a verdict: the run still shows Safari ends a session only when the page sends into the loss, and the server saw every session end when the page closed it, not by a timeout.
