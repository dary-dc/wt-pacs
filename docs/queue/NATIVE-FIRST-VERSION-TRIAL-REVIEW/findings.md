# NATIVE-FIRST-VERSION-TRIAL-REVIEW: findings

*2026-12-23, blind (this session wrote none of the work). Reviewed: PR 768, `claude/native-first-version-trial` at
`dc65f17f8`, against `docs/native/evidence/first-version.md` §5 at `377388818` and the queue's §Reviews.*

**Verdict: no blocker. Ready to merge: `claude/native-first-version-trial`, `dc65f17f8`** (into
`claude/native-first-version`; this row does not merge, as its row says). One major, M1, is a theory error that changes
no verdict; its action goes to the fix row that already owns the subject (NATIVE-NEW-CONNECTION-TRANSFER-FIX, amended
in the queue file), not a new row. Minors m1 to m4 for the row that gathers minors.

## What was checked, and how

| check | how | result |
| --- | --- | --- |
| page before the first counted run | `26e830e4a` (17:25:38) is in the tree of `a748d1a71`, the commit run 51394052771 ran (created 17:25:49); the workflow has one run only; `git diff 26e830e4a dc65f17f8` touches only the page's §5 | holds; §1–§4 unchanged after the run; no code changed after `a748d1a71` |
| rows are the artifact | artifact 17689384700 of run 51394052771 downloaded, `diff -r` against `runner/` | identical, 876 files; `cert.pem` left out, `SOURCE` added |
| numbers recomputed | (a) `first_version_rows.py` rerun on a copy: `runs.tsv` and `summary.txt` byte-identical; (b) an independent reading written by this review from `rows.tsv` (`due` and first `last_byte` per frame; jump wait = frame 32's last byte − its `due`) | P1 late rounds, P2's 12 differences (9 outside −0.16..−0.04, 11 below −0.10), P3's and P4's B-jump differences all equal to the ms |
| build against §5's list | code read (`run.rs`, `reader.rs`, `wire.rs`): dial spawned off the loop, asks on the old until `on_dialled`; due times from the reader's schedule; jump; half switch; plain arm closes the old before the dial; `in_flight` row | all present; `emulate.sh` replaced by `emulated.py`'s topology, said on the page (§2) |
| tests | `cargo test -p switch-client` (33 pass), `first_version_rows_test.py` pass | |
| mutants redone | nine in Rust, each named mutation of the page's §2 table: handshake awaited in the loop; due taken from the actual ask; jump not moving the next ask; jump's frame not due at the jump; half fired at the whole; half never fired; plain arm keeping the old; whole frames left in flight; bytes not counted. Five in Python: the page's five | all killed |
| verdict against §5's rules | each rule applied to the recounted numbers | P1 refuted (W-read make-before-break 2 of 12, both at `φ` < 0.30 − `D_rt`), P2's formula refuted and below −0.10 s in 11 of 12, P3–P5 hold: as the page says |
| arms at their best | 0-RTT refused by the product's server (no early-data ticket); no verdict against the move, so §5's re-run of the move is not owed | holds, but see M1 for what the reconnect's loss is attributed to |
| CI rule | push to the row's branch only, `contents: read`, actions pinned by commit, no secret | holds |
| line-doc size, comment budget | scratch merge onto `claude/native-first-version` (`ed43837ba`, clean), gate's two steps | pass |

## M1 (major, theory; no verdict moves): a new connection already starts at the moved path's window

The page's §5 says (*theory*): "a new connection's congestion window starts small and grows per round trip, where
quinn's move on a new address restarts the server's window at 240 000 bytes". By source, both start at the same
window. *Source*: the trial ran `series-server --raw-quic` with its defaults; `server/src/main.rs`'s test
`parse(&[]).tuning.congestion == Congestion::Bbr`, `initial_window == None`; `server/src/transport/tuning.rs`
`to_transport_config` sets one `congestion_controller_factory` for every connection; quinn-proto 0.11.19
`congestion/bbr/mod.rs` `initial_window: K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE` (200 × 1200 = 240 000);
`connection/mod.rs` `migrate` builds the new path with `PathData::new(..., &self.config)`, whose controller comes from
the same `config.congestion_controller_factory` (`connection/paths.rs`). So the reconnect's new connection and the
move's new path both start at 240 000 bytes (*derived*), which is also *AE* I1's measured `cwnd=240000` after a move.

What follows: NATIVE-NEW-CONNECTION-TRANSFER-FIX's option (b), "set the new connection's initial window to what quinn
gives a moved path (240 000 bytes)", is a no-op as written. And the window does not explain the slower transfer
(*derived*): 240 000 bytes is above the path's bandwidth-delay product (20 Mbit/s × 80 ms = 200 000 bytes), so a
window ramp alone predicts the link's `R + X(F)` = 0.32 s for a whole frame, not 0.40–0.66 s. Candidates for its (c),
*theory, not measured*: BBR's start-up pacing taken from the 333 ms initial RTT before a sample replaces it
(240 000 B / 0.333 s × 2.885 ≈ 16.6 Mbit/s, under the link), the client's stream or connection receive window, the
acknowledgement rate. The move pays the same start (its new path also restarts at 240 000 B and 333 ms, *AE* I1) on
the ~300 kB not yet received.
*Action*: the fix row's brief is amended (queue file, its section) to drop (b) as worded, read (c) first, and correct
the page's §5 sentence in place.

## Minors (for the row that gathers them)

* **m1** B-dead's move is not reported: it showed frame 4 late in 4 of 12 rounds (0.065–0.117 s; rounds 1, 2, 4, 9),
  make-before-break in none. It is no prediction's reading, but it is the one cell where the old path lives and the move
  lost; the page's sentence on P3 ("no slower than the move where the old path lives") would gain it.
* **m2** The reconnect arms' whole-frame transfers in W-jump split 10 and 14 of 24 (≤ 0.49 s: make-before-break
  rounds 0, 2, 4, 7, 9; reconnect rounds 0, 5, 6, 9, 10), not 9 and 15 as the page and the fix row's brief say; ranges
  unchanged.
* **m3** P4's B-dead line compares plain reconnect's late *sum* (frames 4 and 5, 0.555–1.424 s) with a prediction for
  the owed frame alone (0.48–0.77 s); the owed frame alone was late 0.555–1.053 s. The verdict (difference over 100 ms
  in 12 of 12) does not move.
* **m4** `first_version_rows.py`'s `summary()` counting rules are untested: three mutants survive
  `first_version_rows_test.py` (P1's `φ` test reversed, P2's band edge −0.16 moved to −0.17, B-dead's "apart" rule at
  0 s). This review's independent count agrees with the committed summary, so no number here is wrong.

## Commands

```
gh api repos/dary-dc/wt-pacs/actions/artifacts/17689384700/zip > a.zip; unzip; diff -rq x runner/
python3 lab/switch-client/first_version_rows.py <copy of runner/ without runs.tsv, summary.txt>
(cd lab && cargo test -p switch-client)   # and each mutant: one replacement, the named test, restored
```
