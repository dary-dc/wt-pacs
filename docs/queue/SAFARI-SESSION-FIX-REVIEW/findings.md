# SAFARI-SESSION-FIX-REVIEW: findings on PR 607 (`claude/safari-session` at `f9b459403`)

Blind review, 2026-12-22, by a session that wrote none of the work. Read against §Reviews of `docs/queue-measure-2026-12-22.md`,
the fix's brief and `docs/queue/SAFARI-SESSION-REVIEW/findings.md`. The fix is the five commits `3c1407605..f9b459403`.

## What holds (checked)

* **B1 closed, in place.** The "one stream" sentence, the P4 verdict, "What follows", the plain words, T9 in
  `docs/transport/design.md` and T9 in `docs/lines/transport.md` now say one uni stream a frame (`link.rs:132`), macOS 15
  waiting at `open uni` (stream credit), macOS 26 at `write frame` (byte credit), each labelled; a *Corrected 2026-12-22* table
  quotes each retracted sentence beside what is true, as `docs/adr/disk-access.md` §2 does. The credit reading re-derived from
  source: `.context("open uni")` wraps only `connection.open_uni().await` (`link.rs:165`); wtransport 0.7.2's
  `Connection::open_uni` (`connection.rs:212`) awaits `Driver::open_uni` (`driver/mod.rs:191`), which awaits
  `Stream::open_uni` on the quinn connection (`driver/streams/mod.rs:466`), the wait for the peer's stream credit (*derived*).
* **Page first.** The rerun section was pushed alone at `61faa8148` (push 02:37:12 UTC, the repository's activity log); the
  counted run `50955671007` is at `1e8540f01` (pushed 02:37:27, run created 02:37:29), and `61faa8148` is its ancestor. Docs-only
  pushes do not fire the workflow (its `paths`), so no earlier run exists. After it the section was only appended to (Runs,
  Results, Verdict); the lines removed since are the earlier verdict's "the rerun decides" clauses, replaced by the answer.
* **Rows are the run's.** Both artifacts downloaded: `rows.jsonl` and `page.log` byte-identical to
  `lab/safari-session/rows/frame-128k/<runner>/`; `server.log` and `where.txt` identical once ANSI codes are stripped, as the
  Runs line says.
* **The numbers recompute** (*measured*): order `wt ws wt ws wt ws` on both runners; 12 dials `ready`, `webTransport`
  `"function"`, `secure` true; `macos-15` `wt` 3 of 3 frames 0 to 6 exact, frame 7 `FrameTimeoutError` "no byte for 15000 ms",
  `delivered` 917 504 B; its three close lines `err=open uni: connection locally closed` after `misses=8`; `sent=` 655, 656,
  657, `datagrams_tx` 656, 658, 660; `macos-26` `wt` 40 of 40 exact 3 of 3, `sent=` 3 691 to 3 706, closes `stream reset by
  peer`; `ws` 40 of 40 exact 6 of 6. R1 holds, R2 is refuted, R3 holds, as the verdict says; 34 sessions for 200 frames at 6 a
  session recomputes.
* **Inside its fixtures**: loopback, two GitHub macOS runners, Safari 27.2, frames asked one at a time, behaviour only, no time
  quoted, no iPhone claim; the new scope line names the second frame size.
* **Nothing else changed**: the diff touches the evidence page, T9's row, the line's T9 bullet, and `lab/safari-session/`
  (`drive.py` `--alternate`, `make_series.py` `FRAME_KIB`, `run.sh`, the new rows); no product code. m1 (the shuffle's shape
  stated, the rerun alternates), m2 (the ANSI strip stated), m3 (`sent=` named, `datagrams_tx` given) closed as worded.
* **No arm below its best for the question**: the same build and path for both arms; the client reads each uni stream to its
  end (`client/transport/ts/frame-session.ts:183`, the loop ends on the stream's close), and the same client got 40 streams
  on macOS 26, so the withheld credit reads as macOS 15's, not the page's (*theory*: no frame trace shows MAX_STREAMS).
* Comment budget passes on the branch; the page's relative links resolve. The full gate is not runnable in this container
  (no `wasm-pack`, as the fix's log says) and CI runs no gate on this branch; no product file changed.

## Blocker

None.

## Minor (none blocks)

* **n1.** `run.sh` sets `export FRAME_KIB=128` and `--alternate` unconditionally, so §Protocol's 1 MiB shuffled run is no longer
  what the script does, and a caller's `FRAME_KIB` is overridden. The page says "as set, its §Rerun"; `${FRAME_KIB:-128}` and a
  line on the page naming how to run the original would keep both reproducible.
* **n2.** `--alternate` also drops the viewer loads: two changes behind one flag (stated in its help and on the page).

Ready to merge: `claude/safari-session`, `f9b459403` (the review does not merge; the row is "not merged").
