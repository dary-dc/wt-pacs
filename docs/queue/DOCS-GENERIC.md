state: done
started: 2026-12-02 23:32 UTC
heartbeat: 2026-12-02 23:49 UTC
by: h53McJe4
outputs: claude/docs-generic 39e054222 (from claude/eval-release 8233112a7), draft PR 475 into claude/eval-release; DOCS-GENERIC/ (before.txt, after.txt, gate.log, pr-body.md)
## Resume

Done. DOCS-GENERIC-REVIEW is due: a blind review of PR 475 (no number, decision, label or limit lost; the grep run
again in its own words), then merge by the standing rules.
## Result

1. Wording only, 56 files (.md and .html, plus docs/lines/release.md's entry), 0 code files: every hit in code was a
   technical sense ("the server went away"). No document deleted or renamed.
2. docs/design/README.md first: title "The design: the system and its decisions", column "in this release",
   "Open questions" for "Next week's questions", "5G, the next target link, is unmeasured here".
3. Meetings become the dated decision ("rsync was reopened on 2026-10-28"); "for Friday" becomes "in this release";
   "next week" becomes "later"; "The question the team will ask:" headings become the question; presenters become
   readers or newcomers; rehearsals become checks; the 11-13 demonstration becomes the 11-13 build or milestone.
   README's step is now "Before running the demo, from any state" (its two quotes followed).
4. The search (case-insensitive git grep, the two patterns in before.txt), measured: 616 and 146 hits before, 414 and
   109 after. Every hit left has its reason in after.txt: DICOM terms (For Presentation, Presentation LUT), the
   project name DECK, cited slides, verbs ("meeting the bound"), the technical "away", an attribution of a component
   or decision ("the PCS team's design"), the project term "the demo path/tip", a cron schedule. Named exceptions:
   lab/proposals/r1_summary.py:59 prints "after the demo" (code, not changed); docs/lines/codecs.md:217 cites a
   heading on another branch by its name.
5. Judgement calls a reviewer should check: owner quotes about people's activity were paraphrased (release.md
   2026-11-11, lab-off-main.md, design/client.md's "one view is picked for Friday"); "evening" as a measurement
   limit ("one phone, one evening") kept; "the team's and the product owner's to decide" kept as who decides.
6. Gate: scripts/gate.sh --quick, GATE OK in 575 s at 45a4d2b15 (gate.log; ingest-build, numpy, Mesa and nginx
   steps skipped by name). The last commit adds only the line doc's entry.
7. Fixtures: none, nothing timed (documents only).
8. The PR was opened through the REST API (gh api, draft=true), the PR tool named in the prompt being absent here.

For the owner, in plain words: the documents now read as a record of the project, not of the people around it. Where
a sentence said a decision was taken at a meeting or was due on a weekday, it now gives the decision and its date.
"For Friday" reads "in this release", and "next week" reads "later". No decision, number or source was removed.
Whatever still matches the search words is listed line by line with the reason it stays, and nearly all of it is a
DICOM term, a cited source or the project's own words, such as "the demo path".
