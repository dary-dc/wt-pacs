# APP-TRIAL-NO-SOCKET-REVIEW: findings

Reviewed: `claude/app-trial-no-socket` at `ce32f9143` (draft PR 735, into `claude/viewer-in-app-shell` `1572ef1c6`),
2026-12-23 by a session that wrote none of APP-TRIAL-NO-SOCKET, VIEWER-IN-APP-SHELL or their fixes. Not merged (the row
says so).

## Checked and holding

* **Protocol before the counted run.** The page at `80ffabd29` holds §The links, §The visits and the passes, §Predictions
  and §Limits; `git diff 80ffabd29 12065d4d1` on it only appends §Setup runs and the paragraph naming the counted run.
  Run 51294237620 (gh api): `head_sha` `12065d4d1…`, event `push`, attempt 1, created 09:08:37Z, the commit 09:08:32Z;
  outside `docs/`, `12065d4d1` differs from the last setup commit `34361095d` by `lab/viewer-shell/README.md` alone.
* **The table recomputes.** `verdict.py --android-delta 1` on the run's two row files prints the page's table cell for
  cell. By hand over the rows: read-backs worst 0 on iOS (48), 1 on Android (72), `inexact` 0 everywhere; every change row
  switched to `CELLULAR` and back to `WIFI`; every Android change row logs "carrier closed 1006 …Software caused connection
  abort"; the miss (stock 133, messages, round 3): dial at `…880119`, carrier closed at `…880725` (0.606 s), no second dial,
  both asks `painted false`, the status "the downloader failed to start: the app's link closed (1006 …)". Stock 133 shared:
  "1011 shared memory not offered by this WebView" in every row.
* **HTTP/3 `fetch`.** `summary-fetch.txt`: `moved` at both switches of all 10 rounds, `failed 0`, `bad_frames 0`, `in_flight`
  true, for 133.0.6943.137 and 162.0.8232.0 (`webview.txt`). The lab server and page pinned at `8c7d66454` in the workflow.
* **Code.** The contract rerun here (scratch tree, the WASM client stubbed, not run): `transport-app-port`, `-shared`,
  `-scheme` 73 of 73 each, `transport-ws` 71 of 71. The workflow is new, push to its own branch only, `contents: read`, no
  secret, every action pinned by commit. The page's diff is the 16 lines the page names. Merged in a scratch tree onto
  `claude/viewer-in-app-shell`: no conflict, `comment_budget.sh` ok, `docs/lines/native.md` 10 225 bytes
  (`docs/lines/release.md` is 12 676 on the base already, not this branch's).
* **Mutants redone** on `client/transport/ts/app-session.ts`, each rebuilt and the contract run on its link: the record's
  length read big-endian (scheme: 13 fail); the shared memory's credit never returned (3 fail); `ring.slice` made a view
  (1 fails: "frames larger than the ring arrive exact"); the app's `close` ignored on the port (9 fail); the 4000 offset
  of a close code dropped (2 fail). Two survive: see M2.

## Blocker

**B1. The merged tree turns a passing gate step red, and adds a failure to another.** On the merge onto
`claude/viewer-in-app-shell` (scratch, `287037a1d`): `scripts/check_personal_paths.sh` fails on
`docs/native/evidence/viewer-without-socket/setup-797c4485c/h3-stock-driver.log` l. 8 and 11
(`/home/runner/work/wt-pacs/…/handover.py`), where the base prints "No personal path"; `scripts/check_links.py` adds
`PATH docs/native/evidence/viewer-without-socket.md:42: server/src/transport/lab_get.rs` (named beside a branch, not a
commit or a link) to the base's 3 unresolved. Fix: the runner's prefix cut from the committed log (or the traceback
dropped, the error kept), the path given as a link on its branch or beside its commit.

## Major

**M1. A derived number the rows do not give.** §Results: "the longest gap between frames across a switch was 1.50–2.11 s".
The rows' own reading, `longest_silence_ms` in `h3-stock/summary-fetch.txt` and `h3-snapshot/summary-fetch.txt`, gives
1003–2107 ms (stock) and 1002–1688 ms (snapshot); drops alone 1003–1186 and 1003–1112, returns 1005–2107 and 1002–1688.
No reading of the rows found here gives 1.50 as the low end. Correct it in place with the reading named (the field, or the
script), and the drop/return split, still not compared with Chromium's run.

**M2. The carrier's mutants are claimed and not recorded; two survive.** The Result says "mutants of the carrier killed";
neither the page, the line doc nor a commit names them. Redone here (above), two survive the contract: (a) the scheme
reader's `if (have < 5) break;` removed: a record header split across two body chunks is never tested, because
`fake-app.ts` enqueues each header as its own 5-byte chunk, while WebKit may cut the body anywhere; (b) the scheme's
`up("close")` removed: `close()` also aborts the `fetch`, which closes the relay in the fake (and `stop` cancels it in
`Shell.swift`), so the `/close` path is either redundant or untested. Fix: the fake's scheme body re-chunked at seeded
arbitrary boundaries (a test that fails on mutant (a)); `/close` dropped from both sides if the abort is the close (the
simpler form), else a test that tells them apart; the mutants and their results named in the page.

## Minor

* **m1.** "Moved" is the server seeing the same connection from a new address; it does not by itself tell WebView's own
  migration from the kernel re-routing an unbound socket after the default network changed (*theory*). The verdict's "the
  exclusion of WebView read in Chromium's source (*O5*) does not show here" reads past that. The setup run's net log
  already works (`setup-b0edbd933/h3-stock-netlog.json.gz`): one round's log with its migration events would decide it;
  else word the verdict as the observation. The fill surviving holds either way.
* **m2.** The scheme's page→app messages are one `fetch` each (`up`); nothing binds WebKit to start the handler's tasks in
  the page's order (*theory*, not seen in these rows). Say so in §What changes, or carry an order in the query.
* **m3.** §Setup runs item 5 quotes run 51291032385 ("4 of 4 per WebView") without saying the run was cancelled (gh api:
  `cancelled`); say which jobs finished.

## Notes

* **n1.** `ts/build.sh --product` and `viewer/head.js` now name the trial's carrier `app`, product file lists for a lab
  carrier; `deploy/web-files.sh` does not copy it. Keep off `claude/release-v0` until a product form is decided.
* **n2.** `viewer.js` passes the app's port only on the path without an early dial (`dialled` false); a page dialled by
  `dial-link.js` would reach the downloader without it. Not run here; a product form needs it.
* **n3.** The shared clause "the dial it abandoned is closed" now waits one `settle()` for every client, the page says why.

## Verdict

Not ready to merge: B1, M1, M2. The links' results hold as the page states them, the HTTP/3 move as an observation; fix
row APP-TRIAL-NO-SOCKET-FIX and its review appended.
