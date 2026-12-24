state: done
started: 2026-12-24 23:24 UTC
heartbeat: 2026-12-24 23:28 UTC
by: fzyE2RtY
outputs: claude/app-features-by-route, 7c7464708 (line doc a80efbfae), PR 838

## Resume

2026-12-24 23:27 UTC: page fixed on claude/app-features-by-route 7c7464708 (C6, C7a-f; bcd.txt regenerated, 2 rows added); next: docs/lines/app.md, line-doc size check on a scratch merge into claude/app-options, PR 838 body, ledger.py done
2026-12-24 23:25 UTC: scan.py rerun at 120 on 2b7610d05: past 120/26 only WebTransport (n12) and AbortSignal.timeout's TimeoutError (n35), rows to docs/queue/APP-FEATURES-BY-ROUTE-FLOOR-FIX/; next: page edits C6 (B1) and C7 (m1-m6) on claude/app-features-by-route, bcd.py rows URL.canParse_static and await.top_level, bcd.txt from @mdn/browser-compat-data 8.1.14 (npm pack)
2026-12-24 23:24 UTC: claimed. Next: the brief.

## Result

Page corrected in place on `claude/app-features-by-route` `7c7464708` (line doc `a80efbfae`), PR 838 body updated, not merged; each change marked C6, C7a–f.
B1 closed (C6): Android WebView floor 120, set by `URL.canParse` (`client/viewer/list.js:90`, `dial-link.js:62`), in §In short, §2, n35 (§1, §3), `docs/app/README.md` and the owner's paragraph; iOS unchanged (17). `bcd.py` gains `URL.canParse` and top-level `await`; `bcd.txt` regenerated from MDN 8.1.14 (*measured*: the other 71 lines identical).
Checked (*derived*): the review's `scan.py` at 120 over its `files.txt` at `2b7610d05` (rows in this row's folder): past 120 / 26, only WebTransport (n12) and `AbortSignal.timeout`'s `TimeoutError` at 124 (n35, caught); BYOB readers only under the lab's `readMin`; no `ReadableStream` iteration or `URL.parse`.
Minors: m1 "a second loss not read" (C7a); m2 top-level `await` partial on iOS to 26.6, bug's condition not met (C7b, *theory*); m3 the loss before the first paint on `macos-15-intel` added (C7c), but the finding's "fix not in the release" does not hold: `ad5196b11` is an ancestor of `2b7610d05` (git); m4 item 11 passes on §13's bound (C7d); m5 Lockdown Mode as theory (C7e); m6 `new Function` and a content policy, no cell moves (C7f, *theory*).
Fixtures and limits: reading only; MDN 8.1.14 is a third party's summary; a name scan misses property reads and options (the review's to attack); no run.
Gate: stops at prerequisites here (missing WASM build, gate.log); docs-only change; line docs within 12 288 bytes on a scratch merge into `claude/app-options`. No CI run on the branch push.
For the owner: the oldest Android web view our page works in is version 120, not 119: a small helper that checks a web address, used each time the list of series loads, arrived in 120. iPhones are unaffected. Six small wording fixes went in with it; nothing changes which ways into an app remain possible.
