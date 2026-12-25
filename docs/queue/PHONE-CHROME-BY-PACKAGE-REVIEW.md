state: started
started: 2026-12-25 19:37 UTC
heartbeat: 2026-12-25 19:40 UTC
by: EGsFQq9T
outputs: (none yet)

## Plan

Decided: whether `claude/phone-chrome-by-package` (PR 913, `a81df4d24`) is ready to merge into `claude/release-v0`, or which fix rows it needs.
1. Read the row's own diff `e5bccf9e4..a81df4d24` against its brief's (1) to (4).
2. List every `adb` call in `lab/` (the branch tip) that names a browser's package; for each, say whether a person's own browser could still receive it.
3. Rerun the new tests; redo a sample of mutants (both channel orders, the package check, no default on a phone, the verdict's three outcomes).
4. Look for a simpler form; check nothing outside the brief changed (diff stat against the merge base).
5. Run the gate (`--quick --parts lab` at least, the full gate if the container can), say CI did not run if it did not.
Ends "ready to merge: branch, commit" or appends fix rows and their reviews.

## Resume

2026-12-25 19:40 UTC: mutants redone: devtools 6/6 killed; bench_read 4/5 (faster at saturation survives); switches 2/2; viewer_cells Phone 0/4 (no test drives Phone with a package); next: decide fix rows, gate --parts lab, result
2026-12-25 19:39 UTC: diff read; adb calls listed (features-probe/android.sh hardcodes com.android.chrome with no emulator check); 4 test files pass; next: mutants, simpler form, gate --parts lab, result
2026-12-25 19:37 UTC: claimed. Next: the brief.

## Result
