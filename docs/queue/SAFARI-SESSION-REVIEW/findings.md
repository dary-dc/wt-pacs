# SAFARI-SESSION-REVIEW: findings on PR 607 (`claude/safari-session` at `3c1407605`)

Blind review, 2026-12-22, by a session that wrote none of the work. Read against §Reviews of `docs/queue-measure-2026-12-22.md`
and the row's brief.

## What holds (checked)

* **Page first.** `2a2c320e9` (00:15:29 UTC) holds the whole protocol; it is an ancestor of the setup run's commit `66317728d`
  (run `50933750360`, created 00:18:57), so it was on origin before the counted run `50935132395` (created 00:27:24, at
  `1506813e1`). After it the page was only appended to (Runs, Results, Verdict, plain words); no protocol line changed.
* **Rows are the run's.** Both artifacts (`safari-session-macos-15`, `-macos-26`) downloaded: `rows.jsonl`, `page.log` and the
  screenshots are byte-identical to the committed rows; `server.log` and `where.txt` are identical once the artifact's ANSI colour
  codes are stripped (m2).
* **The numbers recompute** from `rows.jsonl` and `server.log`: 12 dials `ready`, `webTransport` `"function"` and
  `secure` true in all 12; frame 0 exact 12 of 12; `ws` 40 of 40 exact 6 of 6; `wt` macOS 15 stalls at frame 7 with
  7 340 032 B delivered 3 of 3, macOS 26 at frame 23 with 24 117 248 B 1 of 3; full sessions `sent=` 29 413 to 29 438
  (735.3 to 735.9 a MiB), the stalled ones 5 158 to 5 160 (7.0 MiB) and 17 102 (23.3 MiB); viewer sessions 5 151 to 5 163.
* **Inside its fixtures**: two GitHub macOS runners, Safari 27.2, loopback, no time quoted, no iPhone claim. Playwright not used.
* **No arm below its best for the question asked**: the server's default feature (`uring`) only changes the read path; the macOS
  substitution sends every read to the pool path (`read_fast_path=pooled_pread`), the same for both arms; `ws` delivers all 40 MiB
  through it.
* **CI rules**: push to the row's branch only, `contents: read`, no secret, actions pinned by the commits `gate.yml` uses
  (`upload-artifact` as other workflows pin it); no existing workflow changed; nothing outside `lab/safari-session/`, its
  workflow, T9 and the line doc. Comment budget passes on the branch.

## Blocker

**B1. The macOS 15 stall is at a stream count, not a byte count; the verdict reads it on the wrong axis.** The evidence says
"Our media rides one stream, so a stream's credit and the connection's cannot be told apart from these rows". The product sends
**one unidirectional stream per frame** (`server/src/transport/link.rs:132`, `connection.open_uni().await?` in `Media::send`), and
the server's close lines tell the two stalls apart (*measured*, `rows/*/server.log`):

* macOS 15, all three stalled rounds and the three stalled viewer sessions: `session closed by peer err=open uni: connection
  locally closed`, after `misses=8` (frame 7 read from the store). The context `open uni` is the first await of
  `QuicSession::open_uni` (`link.rs:165`), which in wtransport 0.7.2 is quinn's `Stream::open_uni` (`driver/mod.rs:191`), the
  wait for the peer's stream credit (*derived* from source). So the server sent frames 0 to 6 whole and waited to **open** frame 7's
  stream: Safari never raised the server's unidirectional stream limit (*derived*; with wtransport's control stream, the 9th
  server uni stream).
* macOS 26, the one stall: `err=write frame: connection lost`: blocked **writing**, a byte credit (stream or connection; one
  frame a stream, so 22 earlier 1 MiB streams passed: *theory*, the connection's).

What it changes: on macOS 15, with 1 MiB frames, bytes and frames are confounded (7 frames = 7 MiB). If the bound is a stream
count, a session stalls after about 7 frames **whatever their size**: real frames of a few hundred KB would stall near 2 MiB, so
"`recycleAtBytes` under 7 MiB" (verdict, result, T9 in `design.md`, the owner's question) would not prevent it; a recycle by
frames (streams) a session would. The plain-words "froze after about 7 MB" carries the same misreading. The bug quoted (319818,
"Flow control never refills") may be either credit; the page cannot say which from its sources.

Fix (SAFARI-SESSION-FIX): correct the claims in place (`docs/adr/disk-access.md` §2 the model), and split count from bytes with a
dated, pre-registered rerun of a second frame size whose total stays under 7 MiB (theory predicts: count-bound, a stall at frame 7;
byte-bound, none).

## Minor (none blocks)

* **m1.** The seeded shuffle of (arm, round) pairs put the three `wt` rounds together (orders 1 to 3) on both runners, as registered;
  behaviour only, so no verdict moves, but "interleaved" is the order's name, not its shape. A rerun should alternate arms.
* **m2.** The committed `server.log` and `where.txt` are the artifact's with ANSI colour codes stripped; the Runs line should say so.
* **m3.** "each `macos-15` `wt` session 5 158–5 160" quotes the `sent=` field; `datagrams_tx` is 5 160 to 5 164. Name the field.

Ready to merge: no, B1 first (the review does not merge; the row is "not merged").
