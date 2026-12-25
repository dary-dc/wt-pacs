state: done
started: 2026-12-25 02:39 UTC
heartbeat: 2026-12-25 02:41 UTC
by: AAAd7KbH
outputs: claude/work-ledger 5a21ec1e1 (findings; APP-ORIGIN-LISTED-FIX appended); reviewed claude/app-features-by-route 857e5ee20, PR 838

## Resume

2026-12-25 02:39 UTC: claimed. Next: the brief.

## Result

Not ready to merge: one blocker, B1, so fix rows appended (`docs/queue/APP-ORIGIN-LISTED-REVIEW/findings.md`).
Reviewed `claude/app-features-by-route` 857e5ee20 (PR 838) blind against `server/src/transport/origin.rs` and run 51706396155's two `series-server` logs.
* B1: the new WIRE.md row says an app's page is refused (403) by default, but `Origins::SameHost` compares hosts and ignores the scheme, so `capacitor://localhost` dialling `localhost:4433` is admitted. *Measured* by compiling `origin.rs`'s code unchanged into a scratch binary in this container (4 cases; the other three refused, as the row says). The fix is APP-ORIGIN-LISTED-FIX, with its review appended.
* Right: a list replaces the default; `probe://app` parses as a flag value; the logs show 6 refusals of `probe://app` and 6 sessions by default, and 0 refusals and 9 sessions listed (the run listed the page's own origin beside the app's, as the new text says to); the Capacitor and Android quotes are verbatim (re-read 12-25); nothing else in WIRE.md changed.
* m1 (minor): Capacitor's Android default `https://localhost` is not named; folded into the fix row.
* Fixtures: one iOS 26.5 simulator run, behaviour only; B1 rests on the code alone, with no app run against a localhost server. No gate run: this review changed no code and pushed nothing to the output branch, and the line doc is left to the fix row.

For the owner: the new note says an app's own page is always refused unless you list it. That is true except in one case: when the app's page calls itself "localhost" and it reaches the server as "localhost" (a developer's setup, such as a phone cabled to a laptop). Then the server lets it in without the list. It is a one-line correction to the note, now queued, and the code needs no change.
