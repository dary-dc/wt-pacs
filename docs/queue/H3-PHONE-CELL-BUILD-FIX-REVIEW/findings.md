# H3-PHONE-CELL-BUILD-FIX-REVIEW: findings (2026-12-21)

Blind review of `claude/h3-phone-cell` at `5ef59f0dc` (PR 586, draft) against `H3-PHONE-CELL-BUILD-REVIEW/findings.md`, the
diff `0942f626e..5ef59f0dc` read whole (`fetch-range.js`, `fetch.js`, `handover.py`, `fetch_dry.sh`, their tests, README,
`h3-fetch.md`, `docs/lines/transport.md`). Nothing outside `lab/session-survival/` and the docs changed. Not merged.

## Closures

* **B1 closed.** `fetchRange` asks `bytes=<have>-<length-1>` and refuses any answer whose `Content-Range` is not
  `bytes <have>-<length-1>/`; `fetch.js` passes `last` into the Range header (the manifest's GET unbounded). A read shorter
  than the file, an answer running to the file's end, and a short clean body are each tested.
* **B2 closed.** `verdict_fetch` reads `void`, "not in these logs", when any answered (`ok`) non-Alt-Svc GET has no access-log
  line, before every other reading; an errored GET's absence voids nothing (tested). Every finished round has three answered
  warm GETs, so another block's logs always void it.
* **m1 closed.** Each of the eight surviving mutants named has a test (precedence, `None` protocol, span end slack,
  `unclaimed_moves` boundary, `issuedAt` silence, `IN_FLIGHT_MS`, tag anchor, "body ended at"); `h3-fetch.md`'s "read as
  written" list names `died` before `moved`.
* **m2, n1, n2 closed** in README, `fetch_dry.sh`'s usage and `h3-fetch.md` (quiche's comment quoted with its commit).
* **M2 closed.** The host check's rows (`rows/h3-phone-host-check-2026-12-21/`, job `20261221-1749-h3-phone-check`, exit 0)
  read: S at `worker_processes 1`, `error_log ... info`, three own GETs `HTTP/2.0 200`, addresses as `remote-1`, removed after
  60 s. As `h3-fetch.md` says, no HTTP/3 GET and no migration line there. No IP address in any committed row.
* **M1** unchanged, the owner's; **m3** a note.

## Checks run

* Tests: `handover_test.py` 39 pass, `fetch-range.test.mjs` ok, `h3_test.py` pass, `comment_budget.sh` ok. The gate not run
  (no `wasm-pack` in this container; no CI on this base).
* **Mutants of this review's own** (12, `mutants.sh`, `PYTHONDONTWRITEBYTECODE=1`): 8 killed, 4 survive (r1).
* **Dry run re-run** (*measured*, the tools' check, not the question's answer): `fetch_dry.sh 2`, nginx 1.29.8 from nginx.org's
  `noble` .deb (sha256 `7d743df9019c…`, unpacked into the scratchpad), headless Chromium 158.0.8127.88, relay at 5 Mbit/s,
  synthetic 40 × 100 KiB series, one cloud container on loopback. Same picture as the fix's: rebinds `died` then `kept`, the
  cut `died`, the whole fill and the 30-of-40 fill (30/30 frames, one retried GET) `died`, Alt-Svc alone `void`, two workers
  `died, kept`; 0 "migrated to path", 431 "no available client ids"; no failed frame, no SHA-256 mismatch. These rows read
  with `/dev/null` logs, and with the fix's own run's logs (another block's), give `void`, "not in these logs", at 12 of 12.
  Rows: `dry-2026-12-21c/`. No phone, no radio, no timed claim.

## Minor

* **r1. Four of my mutants survive; two are test gaps.** (a) The `Content-Range` check without its `/` passes: an answer
  `bytes 0-64999/…` to a read of 6 500 bytes would then start with `bytes 0-6499` and run past the buffer, B1's retry storm
  again; no test pins the `/` (the "to-end" test's `bytes 0-9999` differs earlier). (b) The B2 check skipping the round's
  first GET survives: the test cuts only the log's tail. *Theory*: neither reaches the sitting (nginx answers the range asked;
  a log missing only its head is not a case the procedure makes). The other two are equivalent in outcome (an `h2` GET missing
  from the log voids or falls back anyway; an over-long chunk still fails `have !== length`).

## Notes

* **r2.** `fetch.js`'s bounded Range and the fill's last byte are page code, checked by the dry run's short fill, not a unit test.
* **r3.** This review's first `fetch_dry.sh` attempt timed out at round 0's ready (`page.waitForFunction`, the relay saw no
  packet); the next two runs flowed. Not reproduced, cause not read: the tool's start, not the reader.

## For the owner, in plain words

The fixes do what the review asked. A fill smaller than the series now finishes (I saw 30 of 30 frames), and when the server
logs given to the reader do not cover a round, that round is thrown out instead of being called "kept" (I checked it on my
own run with the wrong logs: all twelve rounds thrown out). The tests now cover the gaps the first review found; two small
test gaps remain that should not matter at the sitting. The lab host check shows the phone server starts, logs with
addresses hidden, and stops. Nothing here changes your open decision (M1): stock nginx will not follow Chrome to a new
network, so expect "died" at every switch.
