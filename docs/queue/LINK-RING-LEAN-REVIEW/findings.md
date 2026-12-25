# LINK-RING-LEAN-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/link-ring-lean` at `4accf0e18`, draft PR 910 into
`claude/app-docs-gather`, against its brief, its page `docs/native/evidence/shared-memory-one-copy.md` and the review
brief (the address on a phone, the copies line by line, a race between a slot's writer and its reader). 2026-12-25.
Labels: **derived** (read from the code at `4accf0e18`), **rerun** (run here, a Linux cloud container), **theory**.

## Verdict

Not ready to merge: two blockers. The page's measured claim stands as written inside its fixtures; the one-copy count
is right; no race between a slot's writer and its reader was found. What fails is around the claim: the app still
cannot reach a server from a phone, and one recovery path in the page loses places for good.

## Blockers

**B1. The native part's server is still compiled in as the emulator's name for its host** (*derived*). The defect found
on a phone (sitting A, A3) moved and was not fixed: `Carrier.kt:49` `const val SERVER_HOST = "10.0.2.2"`, and
`MainActivity.kt:115` builds the dial from it, `"https://${Carrier.SERVER_HOST}:${port}/"`, keeping only the port of the
transport file's `wt_url` and dropping its host. On a phone the Rust client dials 10.0.2.2 and reaches no server.
Simplest fix: dial `wt_url` as the transport file gives it (the workflow then writes 10.0.2.2 into that file for the
emulator, as `h3_switch.sh:39` already does), or read the address from the launch intent; remove `SERVER_HOST`. This
removes a constant rather than adding a flag. Test: the shell's address comes from the launch (a unit test of
`server()`, or the emulator run with the file naming 10.0.2.2, and a grep that no `10.0.2.2` is left in `app/src`).

**B2. A replaced decoder never gives back the places of the frames it held, and then the shared memory stops for good**
(*derived*). `downloader.js:245` `dispatch` sets `rec.bytes = null` once the frame's view of the shared memory has gone
to the decoder, so only that decoder's `done` or `failed` gives the place back (`downloader.js` `worker.onmessage`). When
the decoder is replaced, `replace` (`:796`) terminates the worker and `again` (`:808`) gets the bytes again from the copy,
the cache or the wire. Neither gives back the place the dead decoder held. `replace` runs when a decoder answers nothing
within `decodeMs` (`:791`), crashes (`:882`), sends a message that cannot be read (`:884`, `:1134`), or fails a delta
frame (`:902`, where the frames queued behind the failed one are lost the same way). Places are given back in order
(`carrier/src/lib.rs` `Places::give_back`: "a place is written again only once every older place is back"), so a single
lost place stops all writing at most 16 MiB later. After that the QUIC stream is never read again and the viewer stalls
until the page reloads, because the ring lives as long as the page. On the messages link the same path costs nothing,
since the bytes were transferred and are collected as garbage. The emulator run could not show this: no decoder was
replaced. Fix, simplest first: keep the view on the record at dispatch (`rec.place`), give it back in `replace` for each
record of that decoder, and clear it on `done` and `failed`. The test fails without the fix: the dispatch rig with a
decoder that crashes, or misses its deadline, while it holds a shared frame, and the rig's ring then lapped.

## Major

**M1. The ring's SAFETY contract does not hold across the activity's life** (*derived*). `lib.rs:83` and `android.rs`
`ringOpen` rely on "the Java side keeps the mapping alive for the Ring's life". The Ring is never freed: its `Arc` is
leaked, so its life is the process's. The mapping is held only by `MainActivity.mapping`, and `onDestroy` (`:159`)
closes neither the current `Carrier` nor its session. If the activity is recreated in the same process (a rotation,
say, since `singleTask` does not prevent that), the old session's readers keep writing into a buffer that nothing holds
any more. Whether androidx unmaps it when that buffer is collected is *not found*. Fix with B1: close the session on
`onDestroy`, keep the buffer for as long as its ring, and free the ring (`Native.ringClose`) after the last session has
closed. Or tie both to the process and state that in the SAFETY line.

## Minor

* **m1** Rust mutant survives: `held.told_whole = true` moved above the last `to_page.send(tell(whole)).await?`
  (`lib.rs:305-306`). The reader is then cancelled while the channel is full (256 notices), the page is never told, the
  app never gives the place back, and the place is lost as in B2. The code is right; no test pins the order.
* **m2** JS mutant survives: `app-session.ts:199`, a whole frame told after the session ended, not given back
  (`if (ended) return;`). The contract still passes 70/70. That is the re-dial path the page names. It is untested, and
  its loss would be B2's.
* **m3** `docs/lines/native.md` is 12 271 of the gate's 12 288 bytes: a fix row's line has 17 bytes to spare.
* **m4** The table's "second visit from the cache" row takes its 56 frames from the cache (`cache.read` 56, `wire` 0
  in every `again` row), so on that visit the link carries no frames. That row checks the cache, not the link.

## Rerun here

* Protocol: `53d75e059` precedes the counted run `a23144f35`, and the page is byte-identical between them
  (`git diff 53d75e059 a23144f35 -- docs/native/evidence/shared-memory-one-copy.md` is empty).
* Rows (`run-51828059484-a23144f35/android-rows.jsonl`, 36 rows): 3 rounds × 3 arms × 4 visits. Every `first` and
  `again` check gives received 56, exact 56, inexact 0, unchecked 0. `native.link` reads `messages` on all 12 stock rows
  and all 12 snapshot-messages rows, and `shared` on all 12 snapshot-shared rows. `crossOriginIsolated` is false on stock
  and true on snapshot. There is no "not held" note in any row. The snapshot order is seeded per round (round 3:
  shared, then messages). The stock arm runs first in every round (a separate WebView, as the protocol says). The page's
  table and bullets match the rows.
* Rust: `cargo test -p viewer-shell-carrier` 10/10. Mutants: an early give-back that frees a place out of order, a
  length 1 short, the index not subtracted, a lap's skipped bytes not counted, and no restart at the start when empty
  are each caught. `told_whole` before the send survives (m1).
* Contract: `transport-app-shared` 70/70 (`transport-app-port`, `transport-ts` as the gate runs them). `run.mjs` refuses
  to start without the WASM client, which needs `wasm-pack`, absent here and not installed. The other clients ran from
  an untracked copy with that guard lifted for them alone. Mutants in `app-session.ts`: length +1 (no result: "the asked
  frame arrives" and two others fail), give back at once (5 fail), release offset `at` not `at - 8` (5 fail), late whole
  not given back (0 fail: m2).
* Gate: `scripts/gate.sh --quick` stops at its prerequisites, `missing client/transport/wasm/pkg/transport_wasm_bg.wasm`
  (`gate.log`). Run by hand and green: the TS bundle rebuilt to its pin, `client/transport/ts/test/run.mjs`,
  `scripts/comment_budget.sh`, the line-doc size. CI's gate did not run.

## The copies, line by line (*derived* at `4accf0e18`)

1. QUIC to the place: `lib.rs:295` `uni.read(&mut place[have..])` goes through tokio's `AsyncRead` on quinn's
   `RecvStream`. That is one copy from quinn's reassembled chunk into the place, the read every QUIC client makes
   (*theory*, quinn's design; not read at its source here).
2. Head: `lib.rs:272` `read_exact` into a stack array, then `:290` copies 8 bytes into the place.
3. Notice: a JSON string of about 30 bytes, through JNI `JString` → `WebMessageCompat` → the WebView's IPC. No frame
   bytes.
4. Page: `app-session.ts:204` `shared!.subarray(at + 8, at + whole)`, a view. `FrameSession.deliverPlaced` → `deliver`
   → `toResult` passes it by reference, and the downloader gets it by callback in the same worker.
5. To the decoder: `downloader.js` `dispatch`, `postMessage` with no transfer for a `SharedArrayBuffer`. That is shared,
   not copied (HTML structured clone).
6. Decoder: `htj2k.js` `getEncodedBuffer(n).set(bytes)`, **the one copy after QUIC's read**. `decoder.js:69` gives back
   after `decodeFrame` has returned, so after that copy.
7. Off the decode path: the cache's `copies.set(index, rec.bytes.slice())` at dispatch (synchronous, before the give-back)
   and `owned`'s copies. Both are as the page lists them.

The count agrees with the page: one copy after QUIC's own read on the shared link, plus the cache's when it writes.

## The race between a slot's writer and its reader

None found in the protocol. In the app, `Places` is behind a `Mutex`, and `take` builds its `Notified` before it
checks, so a `give_back` between the check and the wait is not lost. A place is written only by the reader that took
it, and only until it is told whole. `told_whole` is set with no await after the last send, so a cancel cannot fall
between the two. The page reads the 8-byte head only after the `n = 8` notice, and reads the body only after the whole
notice. The page gives a place back only after the decoder's copy (`decoder.js:69`) or after its own copy (`owned`). The
app gives back only places never told whole, and the page only places told whole: the two never give back the same
place. Visibility of the app's stores to the page across processes rests on the IPC that carries the notice acting as a
barrier (*theory*; no source read here). The defects found are lost give-backs, not races: B2, m1, m2.

## Fix rows appended

LINK-RING-LEAN-FIX (B1, B2, M1, m1, m2; m3 kept within the size) and LINK-RING-LEAN-FIX-REVIEW, in
`docs/queue-measure-2026-12-22.md`.

## In plain words, for the owner

The test app's new link works the way its page says: on the emulator the pictures arrive intact, and between the
network code and the decoder there is only the one copy the page counts. Two things stop it from being merged. First,
the app still has the emulator's private address for the server written into its code, so on a real phone it would
connect to nothing. That is the problem found on the phone this morning: it moved to another file and is still there.
Second, when the viewer replaces a decoder that crashed or stalled, the shared memory that decoder was reading is never
handed back. The memory is reused strictly in order, so after one such loss it fills up within 16 MB and the viewer
stops receiving pictures until the page is reloaded. The emulator run never replaced a decoder, so it could not show
this. Both are small fixes, and a fix row with its review is queued. A third, lesser point: the app does not close its
connection when Android recreates its screen, so the old connection could write into memory nobody holds any more.
That fix goes in the same row.
