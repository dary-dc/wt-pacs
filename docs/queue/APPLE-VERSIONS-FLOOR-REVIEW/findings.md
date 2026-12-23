# APPLE-VERSIONS-FLOOR-REVIEW: findings (2026-12-23)

Reviewed: PR 743, `claude/apple-versions-floor` at `feee5a2a9` against `claude/release-v0`, blind (written by another session).
Fixtures and limits: documents and code read at that commit; no browser, Apple device or simulator run.

## Checked

* Documents only: 6 files under `docs/`, nothing in code (`git diff --stat`).
* The rule once, in `docs/CLIENTS.md` §Apple versions the product assumes, beside its §On WebKit table (no other doc owns browser support).
* Sources re-read: browser-compat-data `api/FileSystemFileHandle.json` `createWritable` safari `{"version_added": "26"}`,
  safari_ios `mirror`; `api/WebTransport.json` safari `{"version_added": "26.4"}` (main, read 2026-12-23). The WebKit
  quote "Safari 26.4 adds support for WebTransport" is verbatim in `safari-session.md` §Sources.
* The cache writer: `client/transport/cache.js` writes with `createWritable` only (lines 75, 113): "the cache's only writer" holds.
* The 26.0 to 26.3 path, read from the code: `ts/session.ts:37` `new WebTransport`; `downloader.js` `firstDial` rethrows
  anything not a `DialTimeoutError`; `viewer.js:354` `fail(\`connect: …\`)`; `head.js:39` picks `?client=`, then the
  transport file's `client`, then `ts`. Holds.
* macOS: Safari 27.2 on macOS 15.8.3 and 26.7.3, the 7-frame stall on 15 and once in three after 23 frames on 26, and
  "the macOS version, not Safari's, decides" as *theory*: all as `safari-session.md` says.
* Older iOS as a target: none left (grep of `docs/`, `client/`, `lab/` for iOS and Safari below 26); the remaining
  mentions are version facts in evidence.
* Scratch merge onto `claude/release-v0` (`05ba59a3a`, no conflict): line docs within 12 288 bytes (client 12 276);
  links 3 unresolved, the same 3 as `claude/release-v0`; no personal path. The rest of the gate not run (docs only).

## B1, in the appended fix brief, not in PR 743 (corrected at `049d0a38b`)

APPLE-VERSIONS-FLOOR-FIX's step (1) switches to `ws` only "when neither `?client=` nor the transport file names a
client". The deployment's transport file always names one: `deploy/server-start.sh:6,32` writes `"client": "$CLIENT"`
with `CLIENT` defaulting to `ts`. So on a plain link the fix would change nothing a reader on 26.0 to 26.3 sees. Only a
dialling link (`?port=`), whose transport is `lab.transport ?? {}`, would reach it. The fix brief now says this. It
asks for a `ts` from the transport file or the default to become `ws` when `WebTransport` is absent and `?client=` is
absent, checked with a transport file naming `ts` and with a dialling link. The fix row was not yet taken, so no new row.

## Minors (no fix row)

* m1 `docs/lines/client.md`: "a fix queued (`claude/apple-versions-floor`)" names this branch, not the fix's
  (`claude/apple-versions-floor-fix`).
* m2 `docs/client/design.md` Decided row: the date without "the owner" (CLAUDE.md: the choice, the date, whose), and
  "stop with an error" without *read from the code, not run*.
* m3 `CLIENTS.md` macOS bullet: "stops granting streams" is *derived* in `safari-session.md` (stream credit); unlabelled here.

Ready to merge: `claude/apple-versions-floor`, `feee5a2a9`.
