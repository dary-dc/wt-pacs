state: done
started: 2026-12-23 00:23 UTC
heartbeat: 2026-12-23 00:25 UTC
by: rarp4Brf
outputs: claude/surface-census, 668c02b25, PR 677

## Resume

2026-12-23 00:23 UTC: claimed. Next: the brief.

## Result

Done 12-23. `claude/surface-census` `a758e951e` + `668c02b25` (PR 677 updated, docs only; nothing outside `docs/`).
Each finding the brief names corrected in place, each correction marked *Corrected 2026-12-23 (review)* beside what it said:
B1: `surface-census.md` P4, `page.md` C5, M2 and §5 now say `check-view.js:97` reads `stats().exact`, `seen` holds no
per-route exactness, the lab readers named (levers.js:66 → top-first/run.mjs:382,483; top-first/page.js:61;
total-time/page.js:53; dispatch-rig.ts:730); P4 stays unless the lab counts the split itself.
M2: P2 and `client.md` C7 keep the app's one-call `View.connect` (design/client.md:21, viewer.js:350). M1: U1 and
`client.md` C4 say an old alias is refused by name. m2: P6's never-run scoped to the viewer checks, the paint check named
(gate.sh:213). m4: the plain-words paragraph says exact and a drop were not run, and names the corrections. m5: row and
arm names replaced across the census pages by what each is; `docs/lines/client.md` back to "on phones and desktops".
Checked: every cited file:line re-read by `sed` at the tip; `comment_budget.sh` ok; line doc 12 284 bytes (under
12 288). The gate was not run (docs only; the brief's checks are the three above).
In plain words: the census wrongly called one lab-used counter a duplicate; that is now said and the candidate made
conditional, and the smaller wording issues the review found are fixed. SURFACE-CENSUS-FIX-REVIEW is next.
