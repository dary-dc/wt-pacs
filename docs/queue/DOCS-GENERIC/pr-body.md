## What

The documents describe the project: what it does, why, and what was measured. This change rewords every place in `docs/` and `README.md` that described people's activity: meetings, presenters, rehearsals, who was away, the date or audience of a demonstration, weekdays used as deadlines, and headings such as "The question the team will ask". Every decision, date, number, label, source and limit stays.

* "for Friday" becomes "in this release", "next week" becomes "later" or the open item's name, and a meeting's date becomes the date of the decision ("rsync was reopened on 2026-10-28").
* `docs/design/README.md` gets a new title and a column "in this release", and "Open questions" replaces "Next week's questions".
* Headings that named a meeting now state the question ("Open questions").
* The README step "Before the demo, from any state" is renamed "Before running the demo, from any state", and the documents that quote it follow.

This is wording only. No document is deleted or renamed. No code or code comment changed, because every hit in code was a technical sense ("the server went away"). In total, 55 files change, every one of them `.md` or `.html`.

## The search, before and after

The pattern (case-insensitive `git grep`) matches meetings, presentations, presenters, presents/presenting, audience, the seven weekdays, next/this week, the team/team's, away, weekend, tomorrow, tonight, demo day, deck and slides. A second pattern matches a demonstration's date ("before/after the demo", "12-04", "the owner is away").

* Before, on `claude/eval-release` `8233112a7`: 616 hits for the first pattern, 146 for the second (`docs/queue/DOCS-GENERIC/before.txt` on `claude/work-ledger`).
* After: 414 and 109. Each remaining hit is listed with its reason in `docs/queue/DOCS-GENERIC/after.txt`. The reasons are:
  * a DICOM term (For Presentation, Presentation LUT/State/Intent);
  * a graphics term (a frame presented);
  * the project name DECK or its file `deck.db`;
  * a cited source (IETF, RSNA or WG-04 slides);
  * a verb ("meeting the bound");
  * a technical "away";
  * attribution of a component or decision ("the PCS team's design");
  * the project term "the demo path" or "the demo tip";
  * a cron schedule;
  * a file name on another branch.
* Named exceptions:
  * `lab/proposals/r1_summary.py:59` prints "after the demo". It is a code string, and the brief allows no code change.
  * `docs/lines/codecs.md:217` cites a heading on another branch by its name.

## Checks

* `scripts/gate.sh --quick` on this branch (`45a4d2b15`): **GATE OK in 575 s**. The steps that need the ingest build, numpy, Mesa or nginx are skipped by name (`docs/queue/DOCS-GENERIC/gate.log`).
* Fixtures: none. This change is to documents only, so nothing was timed.

## For the owner

The documents now read as a record of the project rather than of the people around it. Wherever a sentence said a decision was taken at a meeting or was due on a weekday, it now gives the decision and its date. Plans "for Friday" now read "in this release", and anything "next week" now reads "later". Not one decision, number or source was removed. What still matches the search terms is listed line by line with the reason it stays. Almost all of it is a DICOM term, a cited source or the project's own words, such as "the demo path".
