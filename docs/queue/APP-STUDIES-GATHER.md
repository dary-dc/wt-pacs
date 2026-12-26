state: done
started: 2026-12-26 12:26 UTC
heartbeat: 2026-12-26 12:41 UTC
by: JjcREYzF
outputs: claude/app-studies-gather, 2b57114d6, PR 990

## Resume

2026-12-26 12:34 UTC: All minors closed or answered, line docs within size (pushed 3542c2c7c). Next: gate (scripts/gate.sh --quick --no-browser --brief --log /tmp/wt-ledger/docs/queue/APP-STUDIES-GATHER/gate.log), then gh pr create --draft into claude/app-docs-gather, then ledger.py done.
2026-12-26 12:31 UTC: Gathered 9 PRs (966, 974 left out); minors closed: computer-native-reasons M1-m3, cubic m1-m2, drain m1-m4, ring m1-m3 (pushed 33ac5a75b). Next: background m1-m4, links kit m1-m2, doors m1-m2, app README M1-M3 m1-m3, line docs, gate, PR.
2026-12-26 12:29 UTC: Gathered 940, 954, 926, 933, 970, 967, 971, 944, 982 on claude/app-studies-gather (pushed); 966 and 974 left out (relay endpoint conflict with 940's carrier-ask-wait: joining picks a relay neither ran). Next: the minors from each review's findings.md, then line docs, gate, draft PR.
2026-12-26 12:27 UTC: Merged 940, 954, 926, 933 onto claude/app-studies-gather (conflicts: line doc, docs/app/README.md, Shell.swift union). Next: 970, 966, 974, 967, 971, 944, 982 at their reviewed commits, then the minors from each review's findings.md.
2026-12-26 12:26 UTC: claimed. Next: the brief.

## Result

Done: claude/app-studies-gather 2b57114d6, draft PR 990 into claude/app-docs-gather; not merged.
Gathered --no-ff at each last review's commit, bases first: PRs 940, 954, 926, 933, 970, 967, 971, 944, 982.
Left out and named: PRs 966 and 974 (reviewed, no blocker). 966's relay dials quinn::Endpoint::client, while 940's carrier-ask-wait gives the relay native_client's endpoint. Joining them means picking one, and the result is a relay one of the measured runs never used. Their minors stay with them.
Conflicts resolved: Shell.swift (both visit sets, not compiled here), link-total-cost android.sh and README (971's resume with 982's CONGESTION_ARMS, default unchanged), docs/app/README.md (944's reviewed rewrite), line docs (de-duplicated, within size).
Minors closed or answered, each listed in the PR body: ring m1-m3, doors m1-m2, computer reasons M1 (20 000 lines for native screens only, 3 300 for native decoders, corrected in place) and m2-m3, background m1-m4, drain m1-m4, links kit m1-m2, the app page M1-M3 and m1-m3, cubic m1-m3. Two lab fixes come with tests that fail without them: losses.py's fallback, and table.py's not-decided message. The iPhone workflow's runtime pick was fixed and read against its recorded list, not rerun.
No new run, no new number. Fixtures are the gathered pages' own: emulators and simulators on cloud runners, behaviour or ratios, no phone.
Checks: gate --quick --no-browser --parts lab OK, --parts native OK (named steps skipped for absent tools); the product part stops at its prerequisites (no WASM client); comment budget ok; check_links 3 unresolved, as the base; Swift not compiled; CI's gate does not run into this base.
In plain words: nine reviewed app studies now sit on one branch, ready for the owner to merge as one, with their small slips fixed. The Android trial and the iPhone return built on it stay separate. They need a choice of which test relay to keep, and a run to go with that choice.
