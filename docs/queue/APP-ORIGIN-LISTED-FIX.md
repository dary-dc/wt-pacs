state: done
started: 2026-12-25 02:58 UTC
heartbeat: 2026-12-25 03:01 UTC
by: KYFvPS9K
outputs: claude/app-features-by-route 2b057e507 (f49d66796), PR 838

## Resume

2026-12-25 03:00 UTC: 03:00 UTC: line doc pushed at 2b057e507. Running scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/APP-ORIGIN-LISTED-FIX/gate.log; next: commit log, scratch merge onto claude/release-v0 for line-doc size, done.
2026-12-25 03:00 UTC: 03:00 UTC: WIRE row, paragraph, m1 and two test cases (mutated twice, both fail) pushed at f49d66796. Next: line doc docs/lines/app.md, gate --brief, done.
2026-12-25 02:58 UTC: claimed. Next: the brief.

## Result

Corrected in place on `claude/app-features-by-route` f49d66796 and 2b057e507 (PR 838), as B1 and m1 of `docs/queue/APP-ORIGIN-LISTED-REVIEW/findings.md` asked:
* `docs/WIRE.md` §Which pages may dial: the app row's default cell reads "403 unless its host is the dialled one (then the row above: `capacitor://localhost` dialling `localhost`)"; the paragraph's "on no host it dials" is "usually on no host it dials".
* m1: Capacitor's Android default `https://localhost` added to the row, with `server.androidScheme` "Configure the local scheme on Android." default `https` quoted (capacitorjs.com/docs/config, re-read 2026-12-25). No other line moved; `deploy/README.md` unchanged (the deployment's page never dials `localhost`).
* `origin.rs`'s `by_default_a_page_on_the_dialled_host_is_admitted` gains `capacitor://localhost` dialling `localhost:4433` (true) and `probe://app` dialling `probe-host.test:4433` (false), *measured*: passes; mutated twice (same-host requiring an http scheme; admitting host `app`), each fails on its own case. The code is unchanged.
* Gate: not run whole. `scripts/gate.sh --quick` (and `--no-browser`) stops at its prerequisite, `wasm-pack` absent in this container (not installed, per the procedure); log `docs/queue/APP-ORIGIN-LISTED-FIX/gate.log`. Run instead: server tests 194 passed 0 failed, comment budget ok, the branch merged onto `claude/release-v0` in a scratch tree with no conflict and every line doc under 12 288 bytes. CI was not run for this row: PR 838 targets `claude/app-options`.
* Fixtures: the unit test only; no app was run against a `localhost` server.

For the owner: the note now says the truth in the one case it missed. An app whose page calls itself "localhost" (Capacitor's default on both phones) and that reaches the server as "localhost" — a developer's phone cabled to a laptop — is let in without being listed. Everywhere else, including the real deployment, an app's page is still refused until you list it. The server's behaviour did not change; a test now pins both cases.
