state: started
started: 2026-12-22 00:12 UTC
heartbeat: 2026-12-22 00:13 UTC
by: djvPCh8X
outputs: (none yet)

## Plan

Decides: which mechanisms in `ingest/`, `carrier/`, `tools/` and the study database earn their cost, as input to COMPLEXITY-DEFENCE.
Read only: `claude/release-v0` at `aa8e4958e`; nothing built into the product, nothing deleted or edited.
1. Inventory every mechanism (cache, buffer, option, fallback, retry, state, check, protocol message, schema, tool) by reading
   the code; for each: lines (code, tests), states, options.
2. Defects each caused: `git log` on its files (fix commits, reverts), cited by commit.
3. Benefit: the number on file (docs/ evidence, reviews, line docs) with its label and condition; none found says "none on file".
   Correctness, data-loss and security guards judged by the failure they stop.
4. Skip what PR 595/598's inventory, COMPLEXITY-AUDIT-report and docs/reviews/ already say; cite, do not repeat.
5. Order by cost over benefit; at most 15 rows in full, the rest one line each; the cheapest settling experiment per row.
Checked: each line count rerun by `wc -l`, each commit cited resolved by `git show`; page at `docs/queue/COMPLEXITY-INGEST/page.md`.

## Resume

2026-12-22 00:13 UTC: 00:26 plan pushed (01f110a13); two read-only inventories running (ingest/; carrier+tools+common study-db) at release-v0 aa8e4958e. Next: write docs/queue/COMPLEXITY-INGEST/page.md on claude/work-ledger from them.
2026-12-22 00:13 UTC: 00:25 plan pushed (01f110a13); two read-only inventories running (ingest/; carrier+tools+common study-db) at release-v0 aa8e4958e. Next: write docs/queue/COMPLEXITY-INGEST/page.md on claude/work-ledger from them.
2026-12-22 00:12 UTC: claimed. Next: the brief.

## Result
