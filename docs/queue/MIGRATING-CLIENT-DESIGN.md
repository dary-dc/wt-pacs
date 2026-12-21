state: started
started: 2026-12-21 16:42 UTC
heartbeat: 2026-12-21 16:47 UTC
by: vEgY2JJg
outputs: claude/migrating-client-design 0b40c1ca4

## Plan

Decided by the brief: a design document, nothing built; the choice stays Open until the owed runs.
1. Read every evidence file of the queue at its reviewed tip (network-change.md, connection-migration.md at 3210857e9,
   migration-mechanics.md at bfb3a29e2, native-migration.md at 18a08d1a4, app-shell-options.md at fc261c2eb), the reviews'
   findings, docs/native/quic.md and docs/client/design.md.
2. Candidates, simplest first: (D) the browser with a fast reconnect (comparator, keeps the whole client); (A) the page in an
   app over a native QUIC part; (B) a shell over the OS's own stack; (C) a full native client. Eliminate only on a sourced hard
   constraint, per platform (Android, iOS; desktop said apart).
3. A best-effort design per survivor: components, who owns what, what of the client is kept, per platform.
4. Theory per survivor on the switches the evidence keeps, labelled; what is unknown; the decision each owed run settles, linked
   to the NATIVE-MIGRATION-THEORY and APP-SHELL-PROBE-THEORY protocols.
5. Write docs/native/evidence/migrating-client.md and docs/native/design.md (CLAUDE.md §Docs shape), branch
   claude/migrating-client-design from claude/release-v0, merging the evidence branches in only as links (they are unmerged:
   link by branch and commit). Draft PR into claude/release-v0.
Checked by: every claim links its evidence; theory/derived/measured labels; no candidate written below its best.

## Resume

2026-12-21 16:47 UTC: evidence file pushed 0b40c1ca4 on claude/migrating-client-design; next: docs/native/design.md, glossary (QUIC part, app shell, local link), docs/lines/native.md, draft PR into claude/release-v0
2026-12-21 16:45 UTC: evidence read; writing docs/native/evidence/migrating-client.md on claude/migrating-client-design (from claude/release-v0 f76188be3), then docs/native/design.md, glossary, line doc, draft PR
2026-12-21 16:43 UTC: reading the queue's evidence (app-shell-options, native-migration read; network-change, connection-migration, migration-mechanics, quic.md, client design next); nothing pushed to the output branch yet
2026-12-21 16:42 UTC: claimed. Next: the brief.

## Result
