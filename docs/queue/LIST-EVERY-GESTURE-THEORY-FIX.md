state: done
started: 2026-12-26 02:42 UTC
heartbeat: 2026-12-26 02:55 UTC
by: nAz1L1iY
outputs: claude/list-every-gesture f3e08467f, PR 951 (draft)

## Resume

2026-12-26 02:53 UTC: page §2,§3,§5 pushed; next §6-§9 (B1 restated, B2, M2 compare, m1, m2), line doc, design line, gate
2026-12-26 02:51 UTC: a36dbe84c: built arm, no-raise and no-let-go mutants, two claims, rows (all, finish-begun, no-raise); --check all hold, each mutant fails its claim. Next: page §2,§3,§5,§6,§7,§8,§9 for B1,B2,M1,M2,m1-m4; line doc; gate; PR 951 comment
2026-12-26 02:43 UTC: Started 02:50: reading findings, page, gestures.mjs on claude/list-every-gesture 5eb70afcf; next: B1 ships-as-built arm, mutants no-raise/no-let-go, page fixes
2026-12-26 02:42 UTC: claimed. Next: the brief.

## Result

Every finding answered on `claude/list-every-gesture` `f3e08467f` (PR 951, draft into `claude/list-bounded`); nothing timed, all **model** or **read**.
B1 (a36dbe84c, a82554b17): an arm "ships as built" added (quinn's 10 MB window in frames: 5 at 0.25 Tf, unbounded at 4 Tf; nothing overtaken); it waits exactly as ships on the bounded server in all 46 configurations, so §6's burst-back loss is a loss to the product as built too; the old column is renamed "ships' asks on the bounded server"; quinn's round robin stated as theory.
B2 (f3e08467f): §8 and §9 conditional: less arriving rejected if a begun frame may pause; tied with whole on every modelled wait if it is finished (0 of 46 differ); a reset clears `arriving` before `notLanded` resends (frame-session.ts:246–248, read), so a frame lost while arriving does not separate them; bytes favour less arriving by about 9 %, code favours whole; whole recommended.
M1: two claims, rule 4 (frames for nothing) and rule 3 (a turn), each failing under its mutant (`no-let-go`, `no-raise`); `--check` all hold; every mutant rerun and listed in §2.
M2: `no-raise` rows kept; §6 and §7 cell 3 compare raised, not raised, finished: both repairs tie ships in burst-back; not raised removes code (Ranks::raise, WantRanks::step), finished adds it and alone rescues less arriving.
m1–m4 fixed as written. Rows regenerated (`--all`, finish-begun, no-raise); the review's numbers for both its mutants reproduce.
Fixtures: series 120, window 24, groups of 1, round trip 0.25 and 4 Tf, no loss, no decode, one viewer.
Gate: stops at its prerequisites (no wasm pkg); by hand comment budget ok, links 3 unresolved (none from this branch), merged onto `claude/list-bounded` 6c7b40300 with no conflict, line docs within size. CI did not run.
Nothing more to act on today: which repair (or pausing) is the owner's open question (`write-ahead.md`), and LIST-GESTURES-TRIAL cell 3 runs the three rules.
For the owner: sending the whole list still wins. The one place it loses, a short burst, it loses to the product as it really runs, not only to the trial's better server; two server fixes remove it, and leaving a begun frame where it is takes code out. The list without what is arriving is only as good as the whole list if the server always finishes what it began, and even then the whole list is simpler.
