# ONE-DOWNLOADER-DESIGN-FIX-REVIEW: findings

2026-12-23, blind (page by im2rnFcx, review by D4roNEhC, fix by FHyVhWH1; this review by 8JCvBAmZ). Read: the fix
commit `70ed6d753` on `claude/one-downloader-design` (PR 761, draft, into `claude/one-connection-trial` at `d9e6158a4`,
which the branch contains) against `91acf7e21`, the page reviewed; code at `d9e6158a4`. Nothing built or run; every
check below is **read** (file and line), **derived** (arithmetic shown) or a source **quoted** as fetched 2026-12-23.

## Scope: nothing else changed

`git diff --stat 91acf7e21 70ed6d753`: two files, `docs/client/evidence/one-downloader-design.md` (+43 −20 together)
and `docs/lines/transport.md`. Every hunk of the page traces to B1 or one of m1-m7. The line doc's three hunks: m8's
"E trial owed" restored, and two words cut ("the longer 12-22 text" → "the 12-22 text"; "link profiles" → "links")
to keep it within 12 288 B (12 284 B): size trims for m8, no claim moved. No code, `design.md` or other doc touched.

## B1: closed as the fix row says

* Option (a) taken, (b) dismissed with a reason ("WIRE describes the planner", the same line): §2, one bundle's bullet.
* The cap's ground, read: WIRE:51 "`to` → the last frame), `{}` is the whole series"; `planner.rs:155-158`
  `to.unwrap_or(last)` with `last = frames − 1`. "One line in the `Command::Fill` arm" (theory): the minimal design
  already gives the planner `exactFrom` for the ask that keeps the fill (`planner.rs:97`), so `to` defaulting to
  `exactFrom − 1` is one expression at line 104. "A fill opening at `from ≥ N` with no `to` is refused": true by
  `fill_range`'s `from > to` (`planner.rs:161`), read.
* 5.6×: (0.46 + 2.11) ÷ 0.46 = 5.59, derived; quoted as sent for each byte needed, not as a saving.
* §3's server row: minimal 9 → 10, cured 30 → 31 in every column using it; nets −3 = 28 + 10 + 12 − 53 and
  +18 = 28 + 31 + 12 − 53; J1's cure 21 = 31 − 10, unchanged at §2 and §3's closing paragraph. Derived, all agree.
* §5: the cap made step 1 (the server before ingest, "No store has `exactFrom` yet: nothing changes"), ingest step 2
  now holds for any client ("the server caps a `{}`"), step 4 adds WIRE's `to` rule. §1's decision still cites step 3
  (the client under a lab key): right after the renumbering.
* The test named for the trial: "a `{}` fill on a one-bundle series ends at N−1 (mutated by dropping the cap: it then
  serves to 2N−1)" in §3's tests paragraph.
* The owner's paragraph names the change in plain words and still reads "about even in lines" (−3).

## m1-m8: each answered

* m1: `git diff --numstat 524e57ed0 d9e6158a4 -- client server`, tests, `dist/`, manifest out, rerun here:
  consumer 5/0, downloader 28/2, frame-session 21/2, controller 13/0, view-worker 1/0 = +68 −4. The page's command and
  count match; net +64 in §3.
* m2: the controller's three uses and the fakes named as changed, not counted.
* m3: the shared cache's stop at 256 MiB (`cache.js:32`) and two budgets under one key space named in §3's caches row.
* m4: §4's column header says it is the exact frame alone, up to 1.22× with the view frame.
* m5: §5 step 4 names §The envelope's line (WIRE:87, read: "the series' metadata names the codec, not the envelope").
* m6: the window lever and its 2 × 2.11 MB on one bundle in §Fixtures and limits.
* m7: pooling weighed and ruled out on a sourced hard constraint. Each quote checked at its source: the W3C
  WebTransport Candidate Recommendation Snapshot of 30 July 2026, §3.1: "There may be multiple WebTransport sessions on
  one connection, when pooling is enabled."; Chromium commit `4d17a2f9` (2021-04-08): "This adds support for
  WebTransport over HTTP/3 within a dedicated QUIC connection (no pooling supported)."; caniuse, `allowPooling`:
  Chrome "160 - 162: Not supported", Chrome for Android "159: Not supported". All verbatim.
* m8: "E trial owed" back in `docs/lines/transport.md`.

Checks on the branch (it contains its base, so the scratch merge is the branch): `scripts/check_links.py` 3
unresolved, the same older three (`docs/av1/queue.md:180`, `docs/cloud-queue.md:9,230`); every line doc within
12 288 B (largest: transport 12 284, client 12 282). The full gate not run: docs only, no code changed.

## Minor (no fix row; for the row that gathers minors)

* n1. m3's "about 120 presses (256 MiB ÷ 2.11 MB)" is 268.4 MB ÷ 2.11 MB = 127 (derived), and fewer once the view
  frames already cached are counted; "about 120" understates the first and ignores the second. Wording only, inherited
  from the review's own m3.
* n2. For the trial: a `{from ≥ N}` fill is refused with `fill_range`'s reason "StreamFrames A..=N−1 outside 0..=2N−1",
  which names a range the client never asked; the trial's test may want the reason to name the view's end.

## Verdict

B1 closed by (a), m1-m8 each answered, nothing else changed. No blocker.
ready to merge: claude/one-downloader-design, 70ed6d753 (not merged: the brief says not merged).
