# VIEWER-ACROSS-DROPS-FIX-REVIEW: findings

*2026-12-23, blind (this session wrote none of the work). Read: `claude/viewer-across-drops` at `e8a4fba8e` (PR 721, draft,
into `claude/short-drops`) against `1ae4e062b`, the review it answers (`docs/queue/VIEWER-ACROSS-DROPS-REVIEW/findings.md`),
the committed rows `lab/redial-after-drop/rows/{counted,setup-2}/` (`rows.jsonl`, `server.log`) and
`client/transport/downloader.js` at that commit. Every number below was recomputed from those files by a script of this
session's (times from each round's `restoredAt`, R).*

## What holds

* **Nothing else changed.** `1ae4e062b..e8a4fba8e` touches two files: the evidence page (§Setup's bullet, §Results' new table,
  §Verdict's mechanism bullet, the owner's paragraph, a closing rerun note) and `docs/lines/transport.md` (the entry marked
  corrected, two words trimmed for size). No prediction, threshold, row, script or workflow moved; the decision (b) stands.
* **B1 closed.** The table's rows recompute (*measured*): order 6 R+0.89 (`after 4008798us. Timeout:4s`), order 7 R+0.95
  (`4082705us`), order 13 R+0.16 (`error 46`) and R+0.94 (`4092326us`), order 16 R+0.17 (`error 46`), order 8 no handshake
  ended (its one line after R, R+2.49, is a session's `connection lost: timed out`, not a handshake). First asks after R:
  2.03, 2.01, 2.03, 2.90, 2.89 s. Quotes match `server.log` verbatim. The dial starts recompute to R−3.122, −3.129,
  −3.151 s, which is the cut (`cutAt`) +0.065–0.078 s and the reader's first step after it (+0.052–0.064 s) +0.013–0.017 s:
  the page's "0.01–0.02 s after the cut's first step" holds. *Derived*, and it agrees with `resume()` (a rejected dial sleeps
  `redialMs` 1000, then dials) and `deadlines.dialMs` 5000 (`survival` is on by default): a 4 s close at R+0.9, +1 s, +a
  loopback dial ≈ R+2.0. The mechanism is labelled *derived*, the `error 46` cause left undetermined with what decides it.
* **m3 closed.** In setup 2 (order 4, Safari control) the session that ended 07:07:29.04 with `fill_misses=1 tile_misses=6`
  carries the round's first ask (07:06:02.91) and the five late ones (07:06:18.95–18.99): the round's first session. The
  second, `fill_misses=1 tile_misses=0`, ended 07:06:22.46, R+16.38 s. As the page now says.
* m1 and m2 noted for reruns, as the brief allows. Line doc 12 286 bytes; the branch already contains `claude/short-drops`'s
  tip `54c595106`, so the scratch merge is the branch itself, within 12 288. No CI run exists for this docs-only commit.

## Minors (no fix row: one row gathers them, §Rules of this file)

* **m1** A new sentence is wrong: "Order 6 also logged one at R+8.34 s, a dial started R+4.25 s, after the paint". That
  line (07:16:40.12, `after 4082705us`) is order 7's, which opened at order 6's R+3.61 s; it is in the table already as
  order 7's R+0.95. Order 6 logged no other handshake. Drop the sentence (the retraction model). Moves no number or verdict.
* **n1** "the cut's first step" reads as a step of the cut; "the reader's first step after the cut" is what the rows show.

## Gate

Not run: the change is two Markdown files. The gate's line-doc size step was run on the tip and passes.

Ready to merge: `claude/viewer-across-drops`, `e8a4fba8e` (into `claude/short-drops`; m1 for the minors' row).
