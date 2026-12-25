state: done
started: 2026-12-25 03:03 UTC
heartbeat: 2026-12-25 03:06 UTC
by: hWZbn6JK
outputs: claude/work-ledger 3acd9cf0f (findings); reviewed claude/app-features-by-route 2b057e507, PR 838

## Resume

2026-12-25 03:03 UTC: claimed. Next: the brief.

## Result

No blocker: B1 and m1 closed, nothing else changed; not merged, as the row says (`docs/queue/APP-ORIGIN-LISTED-FIX-REVIEW/findings.md`).
Reviewed `claude/app-features-by-route` f49d66796 and 2b057e507 (PR 838) blind against `server/src/transport/origin.rs`.
* B1: the app row's default cell ("403 unless its host is the dialled one") is what `Origins::SameHost` does: it drops the scheme and compares hosts. *Measured*: the origin tests pass (4); two mutants (same-host only for http schemes; host `app` admitted) each fail on the new case meant for them; the first passes the parent's test, so the new case is what pins it.
* m1: `server.androidScheme` "Configure the local scheme on Android." default `https`, re-read on capacitorjs.com/docs/config, verbatim.
* Only the row, the paragraph, the test and one line-doc line changed; comment budget ok; merges onto `claude/app-options` and `claude/release-v0` without conflict, line doc 5 709 of 12 288 bytes. Whole gate not run (no `wasm-pack` here); CI did not run.
* n1 to n3 (wording only) for the gathering row.
* Fixtures: the unit test only; no app run against a `localhost` server.
Ready to merge: `claude/app-features-by-route`, 2b057e507.
For the owner: the note on which app pages the server lets in was wrong in one case and is now right: an app whose page calls itself "localhost" and reaches the server as "localhost" (a developer's cabled phone) gets in without a list; elsewhere an app's page needs listing. A test now breaks if the server's rule changes in either direction. The server's code did not change.
