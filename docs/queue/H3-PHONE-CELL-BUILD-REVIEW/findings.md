# H3-PHONE-CELL-BUILD-REVIEW: findings (2026-12-21)

Blind review of `claude/h3-phone-cell` at `0942f626e` (PR 586, draft, into `claude/migration-official`) against
`claude/h3-outage:docs/transport/evidence/h3-fetch.md` §The rule for the phone's cells with S and the row's brief. Read whole:
`lab/session-survival/fetch.js`, `fetch-range.js`, `arm.js`, `index.html`, `handover.py` (`fetch-summary`, `run`'s fetch arm),
`fetch_dry.sh`, `lab/host/h3.py` (phone mode), their tests, the docs diff. Not merged.

## Checks run

* **Tests**: `handover_test.py` (30), `h3_test.py`, `fetch-range.test.mjs`: all pass. `scripts/comment_budget.sh`: ok. The
  full gate was not run (no `wasm-pack` in this container, as the build found); no CI runs on this base (0 check runs on
  `0942f626e`).
* **Mutants of this review's own** (33 written, 32 applied, `PYTHONDONTWRITEBYTECODE=1`): 24 killed, 8 survive, listed under m1.
  A first pass without that variable left a stale `.pyc` for a same-size mutant of `h3.py` and gave a false reading; rerun clean.
* **Dry run redone** (*measured*, loopback; the tools' check, not the question's answer): `fetch_dry.sh 2`, nginx 1.29.8 from
  nginx.org's `noble` .deb (sha256 `7d743df9…`, extracted into the scratchpad, not installed), headless Chromium 158.0.8127.88,
  the relay at 5 Mbit/s, synthetic 40 × 100 KiB series. Same shape as the build's: rebinds `died` then `kept` or `died`, the cut
  `died` (twice), the fill under a rebind `died` and asked again, the Alt-Svc-only rounds `void` ("a GET before the first switch
  over h2"), two workers as one; 0 "migrated to path" lines, 566 "no available client ids for new path"; every frame's SHA-256
  matched, no failed frame. Rows, labelled logs and the summary: `dry-2026-12-21/`. Nothing on the lab host.
* **Sources re-read** (`sources.txt`): nginx 1.29.8's refusal and its move line (port included, so `label:port` joins the access
  log); quiche: "Note in Chromium client, set_client_connection_id is not called". The build's gap 1 holds and is now *source*,
  not "does not seem".
* **The host check's log**: none to read. The build ended `done` with `h3.sh phone`'s check on the lab host owed (HOST-LOCK held
  by the phone session since 15:42); this review did not take the host either.

## Blockers (fix before the sitting)

* **B1. A fill shorter than the series never completes.** `fetch.js` (pace 0) asks `all` with `Range: bytes=0-` but sizes the
  buffer to the first `fill` frames; the 206 carries the whole series, `body.set` throws `RangeError` once past the buffer,
  `fetchRange` treats it as a network error and asks again from the same byte, every second, until 600 s. Shown on a fake fetch
  (a 1 000-byte file read as 600: thrown after 601 asks, "offset is out of bounds"). `handover.py run --fill` defaults to 60 and
  `usb_cine` has 64 frames, so H1-H3 run with the default read `void` (the round's 90 s budget) with a GET storm on S. The dry
  run hid it (fill 40 = 40 frames). Fix: ask `bytes=<have>-<length−1>` and check that `Content-Range`, or stop at `length`; a test
  with a fill shorter than the file.
* **B2. A round whose GETs are not in the logs reads `kept`.** `verdict_fetch` takes a missing access-log line as no address, so
  `new` is empty and the switch reads `kept` (or `died` only on a retry). With empty logs, the redone dry run's rows read `kept`
  at 4 of 12 switches where the real logs read `died`. The README's W S S W procedure runs one `h3.sh phone` per block while
  `handover.py run` appends to one `rows.jsonl`, so `fetch-summary` with one block's logs prints wrong outcomes for the other
  blocks' rounds, silently. Fix: a round with an answered GET missing from the access log is `void` ("not in these logs"); a
  test.

## Major

* **M1. The rule cannot produce `moved` against Chromium** (the build's gap 1, confirmed from source, above). nginx refuses
  every new path of a connection whose client uses a zero-length connection ID, and Chromium's client sets none. *Theory* for
  the phone: S reads `died` at every switch, the H1-H3 prediction ("`moved` at most switches with one worker") fails by
  construction, and check (i) (two workers lose about half their moves) has no moves to lose. This is the rule's, not the
  build's; the owner decides before the sitting (below).
* **M2. The host check is owed with no row to do it.** Brief (2) asks one short check that S starts, logs a migration line on a
  port change, and stops; the build closed without it, and gap 4 (no HTTP/3 client on the host can change port) means it could
  show start, labelled logs and stop only. The fix row runs it when HOST-LOCK is free, or says why not.

## Minor

* **m1. Surviving mutants (test gaps, no code fault found):** `died` before `moved` when a switch has both a logged move and a
  retry (precedence untested and not in the docs' "read as written" list); a `None` protocol (an errored GET) after a switch not
  read as `fell back` (untested); a move in the last 2 s before the next switch (the span's end slack); `unclaimed_moves`'
  boundary; `issuedAt` in the silence gaps; the fetch arm's wait window (`IN_FLIGHT_MS`), which feeds the verdict's median wait;
  the tag regex's anchor; `fetchRange`'s "body ended at" check (a short body without an error).
* **m2. Broken Alt-Svc carries across rounds.** After a death Chromium may retry over TCP and mark `h3` broken for 300 s,
  doubling; nothing between rounds clears it (flags are not allowed), so the next rounds can read `void`. The voids are shown;
  the sitting should expect them and the README say so.
* **m3. The two logs' sum is not bounded by the results' 1 MiB.** Each is cut at 768 KiB; at the dry run's rate (93 KB of
  `error.log` for 10 rounds) a block is far below it (*derived*), so this is a note, not a fault.

## Nits

* **n1.** `fetch_dry.sh` with the .deb extracted, not installed, waits 30 s and fails with "page.waitForFunction: Timeout": the
  binary's compiled-in `/var/cache/nginx` and `/var/log/nginx` must exist. Say so in its usage line.
* **n2.** `h3-fetch.md`'s "whether anything later sets one is not read" can cite quiche's own comment (`sources.txt`).

## For the owner, in plain words

The build does what the rule asks: the phone page can read a series from the stock HTTP/3 server by plain GETs, retrying from
the first missing byte; the host script starts that server with one or two workers and hides addresses; the reader turns the
server's logs into moved, died, kept or fell back per network switch. I re-ran its loopback test with the same nginx and
Chromium versions and got the same picture. Two bugs must be fixed before the phone sitting: asking for fewer frames than the
series holds makes the single big GET fail over and over, and rounds whose requests are missing from the server logs are
reported as "kept" instead of being thrown out. The bigger point is not a bug in the build: nginx will not follow a Chrome
connection to a new network, because it insists on a fresh client connection ID and Chrome never gives one (both read in
their source). So on the phone S will most likely "die" at every switch, and the rule's prediction that it "moves" cannot come
true. Owner's decision: run S at the sitting as written (expecting deaths, which still measures how fast it recovers), or first
decide whether a server that can follow Chrome is needed (S would no longer be stock nginx).
