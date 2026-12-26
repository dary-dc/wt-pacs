state: started
started: 2026-12-26 12:46 UTC
heartbeat: 2026-12-26 12:46 UTC
by: gSRmTmWw
outputs: (none yet)

## Plan
Blind review of PRs 983 and 984 (NATIVE-LIBS-16K-BRANCHES), against its brief and §Reviews.
1. Diff each PR against its base: only the NDK line (983), `lab/devices/aligned_16k.py` + test as on PR 938's branch, the
   check before each install, the workflow's trigger; anything else is a finding.
2. Claims rerun: the check lines read from the cited CI runs' logs; `aligned_16k_test.py` run here.
3. Mutants redone: the check fed a 4 KB-aligned ELF (and a zip-unaligned entry) must fail by name; the check's call
   removed from run.sh must leave the workflow passing (shows the test is what guards it, named).
4. Simpler form looked for (e.g. NDK pinned in 984 too, a shared check).
5. Line-doc size merged onto each base. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 12:46 UTC: claimed. Next: the brief.

## Result
