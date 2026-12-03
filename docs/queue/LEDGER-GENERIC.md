state: done
started: 2026-12-03 13:45 UTC
heartbeat: 2026-12-03 13:49 UTC
by: NwkY5EoB
outputs: claude/work-ledger 526d63665 (the queue), 43bcd70d4 (docs/lines), 4706155fe f123608a8 c3fc8f0d3 (status files); LEDGER-GENERIC/ (pattern.txt, before.txt, after.txt)
## Resume
Done. Nothing deleted; the list below waits for the owner's yes, file by file.
## Result
1. Wording only, on this branch: the week's queue (64 lines), docs/lines/coordination.md and client.md, and 75 status
   files or their notes in docs/queue/. No state, started, heartbeat, by or outputs line touched; no file of a running
   row touched (MEMORY-CHURN-CLOUD, DEVICE-ROUND-RELEASE, PREVIEW-RUN-REVIEW, PR-TIDY: checked against every commit).
2. The search, measured (`pattern.txt`, DOCS-GENERIC's words plus rehearsal, demonstration, evening, colleagues):
   538 matches in 454 prose lines before, 238 in 205 after. Every line left is in `after.txt` with its reason: a cited
   name (66: rows BRIEF-WEEKEND, THURSDAY-BRIEF, files SATURDAY.md, TONIGHT.md), a measurement condition (45: "one
   phone, one evening"), the rule's own text (21), a technical verb (18), a component's owners ("the PCS team", 16),
   the queue's dated period ("this week", 11), state lines the brief forbids touching (13, the DIRECTION-* and
   PHONE-RUN* outputs lines still say "on Friday"/"tonight").
3. The mapping, as DOCS-GENERIC's: weekdays become dates (12-01 to 12-04), "for Friday" "in this release", "next week"
   "later", absences become the rule they set ("no owner answers on 12-02"), rehearsals "a check on a real link",
   "the team's discussion" "discussion", the owner's activity quotes paraphrased with the decision kept (Amendment 4's
   "for the friday ... with the team", Amendment 2's "one view is picked for Friday", the three outcomes' "deck").
4. Judgement calls a reader may check: the "demo" kept where it is the project's term (DEMO-DEPLOY, the demo series);
   "this week" kept as the queue's period; three quotes of documents on other branches kept verbatim (ask-model §12.15,
   WINDOW-V1-COMMIT/answer.md:189); "the owner touched the phone during counted loads" kept as a test limit.
5. Fixtures: none; nothing timed (documents only). No gate: this branch holds no code a row changes.

For the owner, in plain words: the ledger now reads like the product's docs after PR 475. Where a line said who was
away, which weekday something was due, or who a demonstration was for, it now says the date and the rule. Every
decision, number, row state and date of a decision is where it was. What still matches the search words is listed line
by line with why it stays; most are row names, "one evening" as the condition of a measurement, and "the PCS team" as
the owner of a component. Below is what this branch could lose; nothing is removed until you name it.
## Proposed: what this branch no longer needs (nothing deleted)
History keeps every line; each would be removed by commit and pointed to by its last commit.
1. The product tree of 2026-11-10 (merge-base 017a3ca63 with main): client/, server/, lab/ (25 MB), ingest/, common/,
   deploy/, fixtures/, patched/, patches/, scripts/, tools/, Cargo.*, README.md and docs/ but lines/ and queue*. No row
   reads it; it is 3.5 weeks behind main and a worker could mistake it for the code. CLAUDE.md stays, brought to main's
   plus its one line pointing coordinators to docs/lines/coordination.md (today it differs from main's by that line only).
2. Closed queues no current procedure cites: docs/queue-2026-11-10.md (cited by queue-close-2026-11-13, queue-docs-
   2026-11-14, queue/BRIEF-WED.md, queue/DOCS-SWEEP-inventory.md), queue-close-2026-11-13.md, queue-docs-2026-11-14.md,
   queue-client-2026-11-14.md (cited by queue-2026-11-14 and queue-merge-2026-11-15), queue-merge-2026-11-15.md
   (coordination.md §Open 6), transport-session-2026-11-14.md (queue-client-2026-11-14 only), cloud-queue.md (10-05;
   cited by product docs of item 1). Their results live in their status files and merged PRs. Kept: queue-2026-11-14
   (amendments 27, 28, cited by coordination.md), queue-2026-11-24 (the worker's procedure), queue-2026-11-30.
3. Status files no queue or line doc cites: FABLE-DESIGN.md (11-12; cited only by DOCS-SWEEP-inventory, IMPROVE-1,
   PR-TRIAGE/prs.tsv), PHONE-TONIGHT.md (11-22; cited by nothing).
4. DOCS-GENERIC/before.txt and after.txt (248 KB): grep dumps of the product's docs at 8233112a7 that repeat, verbatim,
   the wording PR 475 removed; DOCS-GENERIC.md's result keeps the counts. (This row's before.txt keeps only path, line
   and the matched word for that reason.)
