## Fix 3 (MIDDLE-PHONE-BENCH-FIX-3, 2026-12-06)

By a session that wrote none of the branch, its reviews or its earlier fixes (`DGbGdywF`). Commits `eb0fb8df9` (code and tests), `3417f7d53` (README), `a29254f37` (line doc) on `claude/middle-phone-bench`. Lab only; nothing in `client/` or `server/` changes.

* **B3, closed.** `together(row)` gives a rate to no set unless every set of the row has a frame inside the window; the frame counts are still returned. So a row whose sets share no window drops out of *both* together medians, and the two medians the verdict compares come from the same rows. `fewest` is taken over the same rows only.
* **The test** (*a split row with no common window counts in no rate*): the apart row alone reads `{ missing: ["view together", "HTJ2K together"] }`; beside two windowed rows (view 100 and 50 ms, HTJ2K 10 and 20 ms) the view's median is 75 ms, HTJ2K's 15 ms (with the apart row's 0.44 ms it would read 10 ms), and `fewest` is `{ htj2k: 25, view: 10 }` (with the apart row, the view's would read 0).
* **The dry claim** (`static_bench_dry.mjs` `lacks`): a lack is accepted when, in every row of that split arm, *some* set has no frame in the window (before: the set the rate names, which after the fix has frames while the other has none).
* **m7, done**: `fewest` is per set, `{ htj2k, view }`, so it says which set a verdict rests thinnest on. **m8, done**: the README's *Tested* line says the dry run reaches the verdict's path only when the sets overlap, the plan's test owning the arithmetic.

**Tested here** (2026-12-06, headless Chromium in a 4-core cloud container; `ingest/tools.sh` built here, meson and `ingest/requirements.txt` installed first):

* `static-bench-plan.test.mjs` green, 7 tests. Mutants, each applied alone, each killed: the shared-window rule dropped (every set's rate kept); the pre-fix rule (a set with frames keeps its rate), killed also by the HTJ2K median's assertion alone with the `missing` assertion removed; `fewest`'s filter dropped (apart rows counted); `fewest` the most.
* **`round_headless.sh --static`, 5 runs: 5 with every claim holding; 1 through the empty-window path**, both splits reading `missing: ["view together", "HTJ2K together"]`.
* The dry claim's mutant (`some` turned to `every`, the shape of the old named-set check): 22 runs on one built directory, it fails the claim in each of the 4 runs that met an empty window and passes the 18 that did not, so the check is what accepts that path.
* Comment budget ok. The full gate not run (four lab files and two docs).

Rows: `claude/work-ledger:docs/queue/MIDDLE-PHONE-BENCH-FIX-3/` (`dry-5.txt`, `mutants.txt`).

**Fixtures and limits.** The synthetic 10-bit pair (64 × 48, 20 frames, Q 8 G 8), `reps=1`, one 4-core cloud host; the plan's synthetic rows for the median. `dbts_b1` not re-run: a row where both sets share a window reads as before. No phone, device cloud, HTTPS host, WebKit or Firefox; the decoders' docker rebuild not run.

**Review owed:** MIDDLE-PHONE-BENCH-FIX-3-REVIEW. Not merged (its base `claude/phone-run-2` is never merged).

**For the owner.** The phone test page compares how fast the two decoders go when they run at the same time. When one decoder finished before the other had drawn a single picture, the page already refused to give the slower one a "together" speed, but it still kept the faster one's speed from that same try, measured while it was effectively running alone. That made the "together" result look better than it is. Now a try counts for both decoders or for neither: only stretches where both actually produced pictures are used, and the page also says, for each decoder, the fewest pictures any of those stretches held, so you can see how thin the evidence is. Five self-checks here passed, one of them through exactly this case. Nothing in the product changes.
