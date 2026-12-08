state: done
started: 2026-12-08 16:46 UTC
heartbeat: 2026-12-08 17:14 UTC
by: UXPN7Buk
outputs: claude/v0-test-gaps 88ef3e22d, from claude/release-v0 77ee2a51e (tests only, and docs/lines/release.md). No PR, not
merged: the row names none; RELEASE-V0-GATHER-3 merges it after V0-TEST-GAPS-REVIEW.

## What was added, one commit each

| finding | commit | test | what it claims |
| --- | --- | --- | --- |
| S1 (V0-TEST-MUTATION-SERVER) | 2958a917b | `server/src/transport/admission.rs` `a_client_with_no_session_open_is_forgotten` | three clients (two IPv4, one IPv6) each admit and drop two sessions; the per-client map is then empty |
| S2 (the same) | 2958a917b | `server/src/transport/origin.rs` `an_allowed_origin_is_an_origin_not_a_url` | `https://h?x` and `https://h#x` added to the refused values |
| F1 (V0-TEST-MUTATION-CLIENT) | 6afc10ead | `scripts/demo-pair_test.sh` | the pair started with `BIND=127.0.0.2` (a loopback alias standing in for a LAN address); both servers' command lines hold `--allow-origin http://127.0.0.2:8765` beside the two loopback pages; the static host is read at the bound address |
| F4 (the same) | 11ef93cf5 | `scripts/pair-check.test.mjs`, last block | `demo-series.sh`'s own leave-out loop, taken from the script's text and run by bash on a folder: a mislabelled exact series is removed, bundle and metadata, then its view on the next pass ("its exact series "s" is not here"); both named in `refused`; its level series and a healthy study left whole; a 10 s timeout so a loop that never ends fails |

## Mutants (measured, each in this checkout, restored after)

| mutant | killed by |
| --- | --- |
| admission.rs:80 `if *from_client == 0` -> `if false` | S1's test |
| origin.rs:46 `contains(['/', '?', '#'])` -> `contains('/')`; -> `['/', '?']`; -> `['/', '#']` | S2's list (each of the three) |
| demo-pair.sh: `"http://${BIND:-127.0.0.1}:8765"` dropped from the list | F1's test (both servers) |
| demo-series.sh: the loop deleted; only `.sbnd` removed; only `.metadata.json` removed; `read -r why id`; one pass then `break`; refusals not written | F4's block (six of six) |

Ten mutants in all, ten killed. The release's tests without these pass on each (V0-TEST-MUTATION-SERVER and -CLIENT measured that
for S1, S2 and F1; F4's were untested before by trace).

## Checks

`scripts/gate.sh --quick` on 88ef3e22d: **GATE OK in 659 s** (PYTHON a venv with `ingest/requirements.txt`, wasm-pack 0.15.0, the
decoder vendor fetched). Skipped by name: cargo-audit absent, the ingest build's steps, the native painter and window checks (no
lavapipe or Xvfb), nginx, Firefox and the GL arms, and `--quick`'s rebuild and absence checks. Comment budget ok.

## Limits

* F1 binds 127.0.0.2, which Linux routes on loopback by default; macOS does not without an alias. The gate runs on Linux.
* F4 extracts the loop by its text (`^until refused=` to the next `^done$`); a rewrite of the loop's first line makes the test
  fail by name, not pass. The rest of `demo-series.sh` (the ingest) is still exercised only by a full run.
* Not in this row: S3 to S5, F2, F3 and J1 to J5 (V0-TEST-MUTATION-CLIENT recommends J2 and J3 next, one test each).

## Resume

Done. Nothing owed. V0-TEST-GAPS-REVIEW is due (not this session).

## Result

Four tests on `claude/v0-test-gaps` close the four gaps the mutation reads named: the admission map forgets a client whose
sessions ended; `--allow-origin` refuses `?` and `#` on their own; the demo pair admits the page at its bound address; and
`demo-series.sh` leaves a refused series out whole, then the views it orphans. Ten mutants, ten killed; gate `--quick` green.
Fixtures: unit tests, the smoke cine for the pair, synthetic two-frame bundles for the leave-out loop; Linux only for F1.

**For the owner, in plain words.** The earlier mutation reads found four places where the code could break without any test
noticing: the server could remember every visitor's address forever (memory growing slowly), a malformed allowed-page setting
could be accepted, the demo started for a phone on the LAN could refuse its own page, and the demo's builder could keep serving
a series it had judged wrong. Each now has a test, and each test was shown to fail when the code is broken that way. Nothing in
the product changed. No decision is asked of you.
