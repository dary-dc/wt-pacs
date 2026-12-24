# OLD-SESSION-CLOSED-REVIEW: PR 813, `claude/old-session-closed` at `afb5c5a1d`

Blind (session 9kiYzVvd; the work's was hyJUrrPc), 2026-12-24, by §Reviews of `docs/queue-measure-2026-12-22.md` and
the brief and plan of OLD-SESSION-CLOSED.

## Checked

* **Page before the run.** `docs/native/evidence/old-connection-after-change.md` was committed at `c42397579`
  (05:31:06), the parent of `ad78896b7`; run 51518379978 (`change-old-connection`, push, success) was created at
  05:31:22 on `ad78896b7`, the branch's only run. After the run the page changed only by the counted section and the
  capture's "as run" note; decision, predictions and protocol are as pushed.
* **Rows recomputed.** From the committed `verdict.jsonl` per tree: bytes sent ÷ twin 1.440, 1.592, 1.804 (measured)
  and 1.012, 1.014, 1.014 (closed); from `sessions.jsonl`: datagrams ÷ twin 1.436, 1.584, 1.787 and 1.012, 1.014,
  1.014; fills 167/184/209 s and 120 s each against 118–119 s; every connection's datagrams and frames as the page's
  table gives them. `lab/app-change-frame/sessions.py` rerun on each tree's `host/server.out` reproduces its
  `sessions.jsonl` byte for byte. Every change on the wire, all fills 56 exact.
* **The arms.** The measured tree is `91cd4ac4e` as PR 806 ran it; the closed tree differs from it only by
  `transport.rs`'s `Drop` and its test (diff read). Both on one runner type, interleaved in the seeded order.
* **Code.** `impl Drop for Session` calls `close` (application code 0). Every `Session` holder in `client/native`
  and the three trial cores (all depend on `native-client`) either closes explicitly first (a second close is a
  no-op in quinn) or wants the connection gone when it drops it; no holder drops a `Session` and expects its
  connection to live. Nothing outside the brief's subject changed but the workflow (new, push to this branch only,
  `contents: read`, actions pinned) and `sessions.py`.
* **Test and mutant.** `a_dropped_session_closes_its_connection` passes here; with the `Drop` body removed it fails
  ("left open: Ok(ApplicationClosed … reason: b\"\")").
* **Gate.** `scripts/gate.sh --parts native,lab --brief` green on `afb5c5a1d` in 191 s (log beside this file; its
  skips are the container's: no pydicom/FFmpeg, no root for netem, no ingest build, no lavapipe). The product part is
  not run: no `wasm-pack` in this container (not installed, by the procedure). `claude/release-v0`'s tip `8d8f81d40`
  is an ancestor of the branch, so the merged tree is the branch's; the line-doc size step (product part) checked by
  hand: `docs/lines/native.md` 10 767 bytes, at most 12 288. CI's gate does not run on this branch.
* **Simpler form.** The brief's plan put the close in the trials' loop; the work put it in `Session`'s drop, so the
  three loops and every other holder take it with nothing added to any loop. That is the simpler form by the file's
  rule ("a fix leaves the code better by its design").

## Blockers

None.

## Minors (no fix row; for the row that gathers minors)

* **m1, a miss not reported.** The page's predictions table gives the measured tree 1.37–1.49 ("as PR 806 measured");
  pairs 2 and 3 measured 1.592 and 1.804, outside it. The page says "the ratios hold on both trees". The verdict is
  untouched (the refutation clause names only the excess's connection and the closed tree's 1.06), but the line
  should say the measured tree's excess ran above its prediction.
* **m2, the mutant fails on who closed, not on a connection left open.** With the drop removed the server itself
  closes the old connection within ~1 s (the 2-frame fill done, the control stream finished), so the test tells the
  fix from its absence only by `LocallyClosed` against `ApplicationClosed`. Its doc ("while the server fills it") and
  its message ("left open") overstate; asking the whole fixture would make the mutant leave the connection open.
* **m3, the test's level.** The brief asked a core test of a network word through `sessions`; the work tests
  `Session` alone, the loop's hand-over seen only in the CI run on Compose (React Native's and Flutter's not run).
  Accepted with the fix moved to `Session`.

Ready to merge: `claude/old-session-closed`, `afb5c5a1d`.
