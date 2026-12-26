# APP-CLIENT-WITHOUT-WEBTRANSPORT-REVIEW, 2026-12-26

Reviewed: PR 977, `claude/app-client-without-webtransport` at `c97fdedb3`, into `claude/page-whole-android`. Blind: this session wrote none of it.

## Claims rerun (this container, headless Chromium from Playwright; behaviour only)

* `client/viewer/crafted.mjs` at `c97fdedb3`: passes ("... without WebTransport, an unnamed client over a WebSocket, the file's app kept").
* The parent's `client/viewer/head.js` (`152c8c9a3`) with the new test: the new case alone fails ("a plain link, a transport file naming app, without WebTransport did not dial client app"; status `client ws`).
* Mutants redone, my own: (1) `t.client === "app"` widened to `t.client !== undefined` (any file's client obeyed without WebTransport): 3 cases fail (ts, wasm, dialling link dial their file's client, not ws). (2) the kept client forced to `"ts"`: the app case fails (and two refusals).
* Rows read, `docs/native/evidence/viewer-without-socket/ios-51921662678-7dfce4bb3/` and `ios-51926435707-c2fe91544/` (macOS runner, iOS 18.6 and 26.2 simulators, `dbts_a1`, one round each; behaviour only): every one of the 12 visits' status names `client app`; 56 received and 56 exact on 18.6 first and again (first run), 18.6 again only (second; its first 45 of 45, still filling); every other visit 0, "the session was lost and could not be re-dialled". As the Result says.

## Nothing else changed

Code: `head.js` one expression and its comment, `crafted.mjs` one case and its check (`want !== "ts" || r.honest`, so `app` needs no honest dial), the two iOS scripts lose `client=app`. Also `page-whole-android.yml`'s build step (`--product` dropped), stated in the Result and made the same way on the base (`da39348bd`). A new workflow on the row's branch, push-only, `contents: read`. The base deviation (page-whole-android, not release-v0) holds: release-v0 has no app client.

Simpler form looked for: none simpler than one disjunct; option (b) not needed.

## Merge onto the base's tip (scratch, not pushed)

`claude/page-whole-android` moved to `40e64284f`. `--no-ff` merge: two conflicts, neither a result: the workflow step's name (take the base's, same command), `docs/lines/app.md` (keep both bullets). Line docs within 12 288 bytes (`app.md` 9 334). Gate: stops at its prerequisites (no WASM client built here; not installed, by the procedure); by hand on the merged tree: transports built, `test/run.mjs` all passed, `crafted.mjs` passes, iOS scripts parse, comment budget one file over (m1). CI's gate did not run on PR 977. Logs: `gate.log`, `by-hand.log`.

## Minors (for APP-STUDIES-GATHER, which merges PR 966)

* **m1** `lab/viewer-shell/serve.sh` on `claude/page-whole-android` (from `301cc59e1`, not this PR) is over the comment budget: 0.26, 11 comment lines to 43 code; the gate's comment step fails there. Cut one comment line (the new `# The server's WebSocket: ...` to a docs pointer, or drop the older origin line).

## For IOS-SHELL-SERVER-LOST (derived, by reading the rows; not measured)

Both runs' relay logs show the "server lost" begins at 18.6's return as `no QUIC answer in 1s: network 0 goes over TCP`, then `Connection refused (os error 61)` on every later dial (1 260 and 1 259 lines): the scheme link's server ran without `--websocket`, so the relay's TCP way had nothing to reach. The base's `301cc59e1` ("the series' server serves its WebSocket for every link, the relay's way past QUIC") serves it, and its run 51932889018 (with `client=app` in the links) drew 56 of 56 on both runtimes. Prediction: on the merged tree, without `client=app`, every frame exact; refuted if a visit after the return still ends refused. That row's first run should be on the merged tree.
