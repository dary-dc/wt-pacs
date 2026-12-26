# PAGE-WHOLE-ANDROID-TRIAL-REVIEW: findings

Blind review (session `uMrmGeqk`; the trial is `MqbExCbd`'s) of PR 966, `claude/page-whole-android` at `648b31d0e`,
against the row's brief, §Reviews and the trial's protocol (`docs/app/evidence/page-whole-android.md`). 2026-12-26.

## Rerun here

* **The doors' check and the relay's host checks** (*measured*, this container, Linux, loopback, the release build at
  `648b31d0e`, `gen_live_cell_fixture.sh`'s 64 frames of 256 KiB): `lab/page-whole/relay_checks.sh` 9 of 9 pass:
  key none/wrong/right 403/403/101; a 64-frame fill over QUIC, SHA-256 `0a7cb7f6…` as the trial's; 40 s quiet, then
  one more ask on that session in 3 ms; UDP dropped, first fill 1033 ms, second 33 ms, the same SHA-256, `no QUIC
  answer` once; no pin, refused. Rows: `relay-host/relay-checks.jsonl`.
* **The relay's mutants, redone from the committed file each** (`mutants/mutants.py`, `mutants/summary.txt`): the
  trial's four fail exactly the checks its `summary.txt` names (key unchecked: key-none, key-wrong; deadline 30 s:
  udp-dropped-1, -2, asked-once; no memory: udp-dropped-2, asked-once; no keep-alive: quiet-session-held). One of mine,
  any `key=` accepted (`starts_with("key=")`), fails key-wrong. All caught.
* **The app's two mutants** (cookie never set, callback not registered) were **not rerun**: the workflow runs only on a
  push to the trial's branch, which this row may not push, and it has no `workflow_dispatch`. Read instead from run
  51908043342's rows: the cookie mutant's load logged `http 403` and timed out with nothing drawn; the noticing mutant
  kept one relay session through both changes. They say what the page says.
* **Lines recounted** by the page's own commands at `9eac7216b` and at the tip (`rustfmt --check` clean): `lib.rs` 368,
  `android.rs` 54, `main.rs` 26; Kotlin `MainActivity` 74, `AssetServer` 59, `Relay` 9 (142), `Lab` 82;
  `git diff e97022228..648b31d0e -- client/` empty. Equal to the page's table.
* **The page's numbers recomputed** from `rows/counted-51905674466/app.jsonl` (21 rows, 3 rounds × 7 visits): first
  picture UDP dropped 2673, 2529, 2483 (median 2529) against 1268, 1456, 1187 (median 1268); fills 56/56 exact ×3;
  on demand 3/3 exact both ways; change 156/465, 208/355, 258/306 ms; return 1544, 2126, 2073 ms; doors all 403 (taken
  inside the return visit); `no QUIC answer` and the server's WebSocket in every UDP-dropped visit and in no other;
  three sessions in every change visit, `timed out` in every return. Equal to the page.
* **Order**: the protocol is in `2531bcf82` (05:24); its one addition in `9eac7216b`, the counted run's own commit
  (run created 05:54); the setup run 51903142548 is at `e96fb083e`, not counted. Pushed before the first counted run.
* **Gate**: `scripts/gate.sh --quick --no-browser --parts lab,native` on the tip (`gate.log`); the product part not
  run (its WASM client unbuilt in this container; the diff touches no product file). CI's gate did not run on PR 966.

## Blocker

**B1. The keyed relay breaks the iOS shell's scheme link** (found by reading; *derived*, not run: no Mac here).
`lab/loopback-relay` now answers 403 to an upgrade without `key=` (`src/lib.rs` `relay`), and its CLI makes a fresh key
each start. `lab/viewer-shell/serve.sh` was taught to pass the printed `ws_url` to the `ws` client, but
`lab/viewer-shell/ios/Shell.swift:44` still dials `ws://127.0.0.1:47100/` + the page's query for every `/carrier`
session, and with `LINK=scheme` the transport file holds `viewer://app/carrier` with no key. So the
`app-trial-no-socket` workflow's iOS job (`LINK=scheme lab/viewer-shell/ios/run.sh`) and `lab/viewer-shell/ios/lean.sh`'s
scheme visits would be refused at the relay's door. Outside the brief: a lab rig other rows rest on, changed without
its run. Fix, simplest first: (a) `serve.sh`'s `scheme` case writes `viewer://app/carrier?<the ws_url's query>` so
`Carrier` forwards the key with the page's query (check that `app-session` keeps a URL's own query when it adds
`ask=`); or (b) the CLI takes `--key` and `serve.sh` passes a fixed lab key that `Shell.swift` holds. Checked by one
run of `app-trial-no-socket`'s iOS job (or `ios/run.sh LINK=scheme` on a macOS runner), exact, and a 403 in the relay's
log when the key is left out.

## Major

**M1. The design's line was not moved** (`CLAUDE.md` §Keeping it true). `docs/app/README.md` still says of the page
kept whole "one Rust relay of about 275 lines and about 110 of Kotlin … with UDP dropped the route as built shows
nothing", while the trial measured it working over the server's WebSocket after 1 s and counted 368 + 54 and 142.
The one line changes in the same commit as the result, with a link to `page-whole-android.md`.

## Minor

* **m1.** The fill row's "the relay's log: QUIC only" is not shown by the kept rows: `run.sh` keeps the last 40 lines,
  which in the fill visits hold no session's `opened` line. Either keep the relay's whole log per visit, or say the
  claim rests on the absence of `no QUIC answer` in the tail.
* **m2.** `relay_checks.sh` stops at the first check whose `fill.mjs` exits non-zero after printing: `|| echo '{}'`
  appends `{}` to a partial line, the row is not JSON and the Python parse of its SHA-256 ends the script under
  `set -e` (the no-keep-alive mutant's rows, trial's and mine, stop after 7 of 9). The mutant still fails its check;
  the later checks are not run. `|| true` and a parse that tolerates a partial line would do.
* **m3.** The key is compared with `==` (`relay`, `AssetServer.answer`), not in constant time. On loopback another
  user's timing of a 32-hex-digit key is not shown to matter; name it, or compare in constant time where the product
  takes this code.
* **m4.** `network_changed` makes a new endpoint even when the network is the one it has (Android calls `onAvailable`
  at registration), dropping the old socket for nothing; cheap, but the check could come first.

## Simpler form looked for

None found that keeps the brief's list: the relay's 94-line start/stop entry is the runtime, the state the change needs
and the accept loop taken from the old `main`; the JNI's 54 are three entry points. The page's own explanation of the
growth stands.

## Verdict

One blocker (B1), one major (M1): appended PAGE-WHOLE-ANDROID-TRIAL-FIX and its review. Everything the page claims
reran or recomputed as written within its scope (one emulator, one runner, this container; no phone).
