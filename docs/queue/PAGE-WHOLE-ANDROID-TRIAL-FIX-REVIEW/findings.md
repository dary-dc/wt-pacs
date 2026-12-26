# PAGE-WHOLE-ANDROID-TRIAL-FIX-REVIEW: findings

Blind review (session `CFeSyKok`; the fix is `QWMaEZPD`'s, the trial `MqbExCbd`'s, the first review `uMrmGeqk`'s) of PR 966,
`claude/page-whole-android` at `40e64284f`, against the FIX brief, its plan and
`docs/queue/PAGE-WHOLE-ANDROID-TRIAL-REVIEW/findings.md`. 2026-12-26.

## The fix's commits, and nothing else

Since the reviewed `648b31d0e` the branch holds this row's commits (`d77f849d8`, `b5df6ef45`, `aaa2e37f0`, `b8a3152c9`,
`152c8c9a3`, `da39348bd`, `ae6f62956`, `301cc59e1`, `40e64284f`) and two other rows' (PAGE-WHOLE-RETURN-FIX: `02d9cb4c3`,
`42014eb85`, `2f5a990f4`, `80a7ca331`; PAGE-WHOLE-RETURN-READY: `72707b992`, `5633d9d82`, `0a1630271`), each reviewed by its
own review row; `lib.rs`, `fill.mjs`, `android/run.sh` and `client/` change only in those. This row's commits touch:
`serve.sh` (the scheme link's query; the server's WebSocket for every link), `ios/run.sh` (`Channels.swift` built; `client=app`
in the scheme link's pages), `relay_checks.sh` (`fill`), `page-whole-android.yml` (the `[ios]` job, the android job skipped
on `[ios]`), `docs/app/README.md`, the evidence page's sections, the rows, `docs/lines/app.md`. Each is B1, M1, m1, m2 or
one of the four lab defects the Result names. Nothing else changed.

## B1, read against the code (at `40e64284f`)

`serve.sh` writes `viewer://app/carrier?${url#*\?}`, the printed `ws_url`'s query (`key=…`); `Shell.swift`'s `Carrier`
dials `ws://127.0.0.1:47100/` + the request's query (line 58); `openingAskUrl` adds `&ask=` when the URL has a `?`
(`frame-session.ts:457`); the relay accepts any `&`-separated field equal to `key=<key>` (`lib.rs:150`). The key reaches the
relay with the page's ask. Closed by reading.

## Run 51932889018, read (*measured*, behaviour only)

`301cc59e1`, push, success; job `ios` on `macos-15`, Xcode 16.4, iOS 18.6 (22G86) and 26.2 (23C54) simulators; `dbts_a1`.
The artifact `page-whole-ios` downloaded: its `rows.jsonl` and `relay.log`, both arms, are byte-equal to the committed
`docs/app/evidence/page-whole-android/ios-51932889018/`. From them: first and again visits 56 received, 56 exact, 0 inexact,
no error, on both runtimes; the return's ask (frame 28) painted on both; 26.2's second visit read 56 from the cache, 18.6's
none. The relay's log has no `no QUIC answer` and no `over TCP` (QUIC throughout, whole log kept). The page says so.

**The mutant**, not redone (a macOS runner only, and the workflow runs on a push to the trial's branch, which this row does
not push): its rows read. The job log shows the `sed` took (`45:    scheme) client=app url=viewer://app/carrier ;;`) and
`403 lines in the relay's log: 18`; the relay's log holds 18 `403 Forbidden` upgrades; the page's start failed ("the app's
scheme answered 502") on first and again, and nothing painted at the return. As the page says.

`relay_checks.sh`'s m2 fix: the committed rows (`rows/relay-host-fix/`) read: 9 of 9 pass; its no-keep-alive mutant 9 rows,
only `quiet-session-held` false. The four failed runs' rows are committed beside it; run 51925820851's 2 258 sessions with an
ask recounted from its `relay.log.gz` (2 304 opened, 46 with none).

## M1: the README's line against the page

`docs/app/README.md` item 5 now says 368 lines of shared Rust (1.29 ×), 54 of JNI, 142 of Kotlin, the page unchanged, every
frame exact, both doors closed, and with UDP dropped the same frames over the server's WebSocket after the 1 s deadline,
remembered on the next dial; linked to `evidence/page-whole-android.md`, *measured* on one emulator, behaviour only. Equal to
the page's §Counts and §The app on the emulator. Closed.

## Minor

* **m1.** The page's iOS row says "the relay's log: five sessions"; the log has six `opened` (session 5, 26.2's second visit,
  with no opening ask, its frames from the cache). Wording only.

## Simpler form looked for

None simpler: the query copied from the printed URL is one line and keeps the key at the door, which the brief's option (b)
would have needed a CLI flag and a key in Swift for.

## Gate

See `gate.log`: `scripts/gate.sh --quick --no-browser --parts lab,native` on a scratch merge of `40e64284f` onto
`claude/page-kept-whole` (`e97022228`), no conflict: GATE OK in 196 s; skipped there: the fetch's rate test, the link profile's namespace test, the native decode, painter and window checks (tools absent here); the product part not run (its WASM client unbuilt in this container); the
line docs within 12 288 bytes (`docs/lines/app.md` 8 791). CI's gate did not run on PR 966.

## Verdict

No blocker. Ready to merge: `claude/page-whole-android`, `40e64284f` (PR 966, into `claude/page-kept-whole`). m1 for the
gathering row. Not merged.
