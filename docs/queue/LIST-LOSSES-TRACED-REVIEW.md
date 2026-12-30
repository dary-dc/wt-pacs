state: blocked
started: 2026-12-30 17:39 UTC
heartbeat: 2026-12-30 17:43 UTC
by: vijNxqv4
outputs: docs/queue/LIST-LOSSES-TRACED-REVIEW/findings.md (ledger 849cdb765); fix rows 1789a7f42; PR 1098 reviewed, not merged

## Plan
Blind review of LIST-LOSSES-TRACED (by edkmxEed; this session wrote none of it), by queue-measure §Reviews and the brief's plan.
Decided: the work is on claude/list-losses-traced bf0ae817b (PR 1098); the ledger page equals the evidence file.
Checks, simplest first: (1) predictions commit 4fbd0df71 precedes the arms commit 9ed444c56, and nothing between changed a prediction;
(2) losses.py rerun on the rows at b16e123c4: its output equals what the page quotes (frames ahead, VOID, bytes twice);
(3) the model rerun: check.txt and arms.jsonl reproduce; the page's numbers recomputed from arms.jsonl;
(4) causes read against server.rs/link.rs/planner.rs/open_frames.rs at the cited lines; (5) each arm at its best (the spec's rules as §4 says);
(6) the brief's asks all answered (list-won gestures run, limits stated, prose for the owner); claim inside the fixtures.
Ends "holds" or blocker fix rows (queue-2026-11-24 fix loop); minors listed, no fix row for them alone.

## Resume

2026-12-30 17:41 UTC: 17:55 UTC: losses.py, run.mjs, compare.py, arms.py rerun at bf0ae817b: arms.jsonl, check.txt, arms.txt byte-identical; candidate B1: SMALL left out of §4/§5 though run (S over T in the model; list's r40 SMALL win unaddressed). Next: code citations, spec §4 against SPEC rules, then findings.
2026-12-30 17:39 UTC: claimed. Next: the brief.

## Result

Blocked on one blocker; fix rows appended. Findings: docs/queue/LIST-LOSSES-TRACED-REVIEW/findings.md.
Reviewed claude/list-losses-traced bf0ae817b (PR 1098), blind. Rerun here: losses.py over the rows at b16e123c4 gives §1 as quoted; run.mjs, compare.py, arms.py give arms.jsonl, check.txt, arms.txt byte for byte (the model is deterministic: this shows the files are the code's output, not that the model is right). Recomputed from the rows: TURN-CLOCK, BURST's third stop (9 382 / 9 493 ms), FLICK and JUMPS c725, all as quoted. Predictions (4fbd0df71) were pushed before the arms (9ed444c56), and §3 is unchanged between them. The model's S arm is spec §4 as written.
B1: SMALL was run and left out of §4/§5. In the model, S is slower than T and L at r40 (162 against 139 and 136 ms) and at r150 (264 against 236 and 232), and the model does not reproduce today's SMALL. Yet §5 and the owner's prose say, with no scope, that S is never slower than today, while SMALL is the list's biggest win (r40 126 against 1 160 ms, bytes 1.00 against 1.07–1.08). The second change made after the predictions (SMALL's stop) is not disclosed. Minors m1–m4: the sixth stop of BURST c725 also lost (867 against 640 ms); a frame sent twice at r40 SMALL; L's value; the c725 loss rests on the fitted send window.
Holds: the causes by rule for every gesture cell, the predictions as scored, the §7 corrections, the scope.
Fix rows: LIST-LOSSES-TRACED-FIX and -FIX-REVIEW appended to docs/queue-list-2026-12-30.md (due 18:00). No other row needed this review. Line doc not touched (the branch belongs to the work's row; the fix row updates it). Gate not run: nothing built.
For the owner: the tracing is right and reproduces. One claim goes too far. It says the design is never slower than today, but the many-small-images test was left out. There the simulation does not match today, and the design came out slower. Nothing needs rerunning: the page must say this win is not yet shown.
