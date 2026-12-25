# How often does a reader jump to an image not yet held?

*Decides:* how much the server's order at a jump is worth (`docs/transport/evidence/write-ahead.md` §5 and §9, on
`claude/server-write-ahead`): under *nearby* a jump waits only during the opening fill, or in a series larger than what
is held, and nobody knows how often readers jump then. Written 2026-12-25 by the JUMPS-THAT-WAIT worker. Labels: **read**
(code at `claude/release-v0` `f238db911`), **derived** (arithmetic shown), **theory**. Nothing here is measured. No real
report was read or copied.

## 1 · What a visit report says today (read, schema 6)

| the question | in schema 6? |
| --- | --- |
| how long each step waited for its picture | **yes**: `steps[k][2]`, ms from the step to a paint of its frame (`telemetry.js` `stepsOf`) |
| whether the frame was held at the step | **no**: the wait alone cannot tell. A held frame still waits for its decode and paint, and a frame on the wire may land in a few ms |
| whether the opening fill was still running | **no**: `fillMs` is ms from the dial's issue (`controller.js` `#arrived`, `now() - this.issuedAt`), but the steps are ms from the page's module running (`viewer.js` `openedAt`). The report holds no offset between the two clocks, and a re-dial moves `issuedAt` |

So step (2) of the plan, a script over today's reports, cannot give the answer. Step (3) was built instead.

## 2 · The field (built: draft PR 919, `claude/jumps-that-wait` `859156ada`, into `claude/release-v0`)

* **Schema 7**: each step is `[ms, frame, ms, where]`. `where` is 0 if a picture was held, 1 if none was while the opening
  fill ran (`fillMs` still null), 2 if none was after it, and `null` until the view tells it. `Controller.whereOf(i)` reads
  `#paintable(i)` and `fillMs` at the reader's show, in the view worker, and a `step` event carries it to the page in the
  steps' order. The opening's own show is no step, and its tell is dropped. No new timer.
* **Cost** (derived): about 2 bytes a step. A report without steps leaves room for about 900 steps in 16 KiB, against
  about 1 000 before. Later steps are counted in `stepsLeftOut`, as before.
* **Consent:** no word changes. "how you moved through the slices" already names the steps, and whether a picture was
  there yet is about the page's loading, not about the reader. Whether this needs new words and a new choice key is the
  owner's call (`telemetry-in-production.md` §7, the rule of 2026-12-24).
* **Reader**: `lab/visit-report/jumps.py visits-*.log`. It prints one TSV row per visit and a summary. For steps and for
  jumps (any step of more than one frame from the step before, a fast wheel or slider step and a wrap from last to first
  included), it gives the share not held, split into in the opening
  fill and after it, and the median wait of those painted. Tried on synthetic lines (`jumps_test.py`, each claim mutated).
  `pauses.py` now reads steps of four (its test fails on the old reader).
* **Checks run**: the client's node tests, the visit-report tests, `cargo test -p series-server reports`, the comment
  budget and the line-doc size. `scripts/gate.sh` stopped at its prerequisites (`gate.log` here): the WASM client is not
  built in this container, and building it needs a toolchain target and a download. The browser steps did not run here;
  CI ran green on `859156ada` (gate, parts, deploy, read 2026-12-25 by the review).

## 3 · How long a jump can wait at all: the opening fill (theory)

*Nearby*'s window is the series' whole decoded frames that fit in 256 MiB (`memoryWindow`). Because the window is set
by decoded bytes, the fill's coded bytes are about 256 MiB × the coded ratio, almost whatever the series. Coded size per
frame is known only for `dbts_b1`: 2.15 MB exact (107.4 MB over 50) and 0.464 MB for its view series `dbts_b1-q8-g8`
(23.2 MB, `docs/adr/stream-shape.md`). The other series are **estimated** at `dbts_b1`'s bytes per pixel.

| series | frames | decoded frame | window (frames) | larger than the window? |
| --- | --- | --- | --- | --- |
| `dbts_b1` | 50 | 17.0 MB | 15 | yes, 35 frames outside |
| `dbts_b_max` | 53 | 27.3 MB | 9 | yes, 44 outside |
| `dbts_c1` | 69 | 4.9 MB | 54 | yes, 15 outside |
| `dbts_a2` | 87 | 4.2 MB | 64 | yes, 23 outside |
| `dbts_a1` | 56 | 4.1 MB | 65 | no |

The opening fill's length is the window's coded bytes × 8 ÷ rate + one RTT (derived; a lower bound with no slow start,
no loss and a constant rate). Links are from `docs/transport/link-conditions.md`, as `lab/write-ahead/table.py` names them.

| fill of | cellular slow (18 Mbit/s) | lab r150 (20) | far, one stream (27) | cellular p50 (100) | Wi-Fi p50 (200) | wired, near (300) |
| --- | --- | --- | --- | --- | --- | --- |
| exact frames, `dbts_b1` (32 MB) | 14.4 s | 13.1 s | 9.7 s | 2.6 s | 1.3 s | 0.9 s |
| exact frames, the other four (estimated, 28–36 MB) | 12.9–14.9 s | 11.7–13.6 s | 8.7–10.1 s | 2.4–2.7 s | 1.2–1.4 s | 0.8–0.9 s |
| view frames, `dbts_b1` (7.0 MB) | 3.1 s | 2.9 s | 2.2 s | 0.6 s | 0.3 s | 0.2 s |
| view frames, the other four (estimated) | 2.8–3.3 s | 2.6–3.0 s | 2.0–2.3 s | 0.5–0.6 s | 0.3 s | 0.2 s |

**What it means (theory).** A jump can wait in the fill only during its first 0.2–3 s on view frames, or 1–15 s on
exact ones. After the fill, a jump past the window waits in four of the five DBT series we hold: only `dbts_a1` fits.
So the second case of write-ahead §5, "a series larger than the window", is the common one among our fixtures, not the
exception. Two corrections for that page, both minors for its review:

* "56 frames of 2.15 MB: 48 s at r150" takes `dbts_a1`'s frame count with `dbts_b1`'s frame size. A window's fill is
  about 32 MB exact, which is 13 s at r150.
* "once the opening fill is done every jump in such a series is held" holds only for `dbts_a1`.

## 4 · How many visits the answer needs (derived)

The bar is the one write-ahead §8's advocate set: at least 5 % of jumps outside the held frames or during the opening
fill. Assuming independent jumps (theory):

* If no jump waits, 60 jumps put the share under 5 % (rule of three, 3 ÷ n, 95 %).
* If a tenth wait, about 140 jumps put it above 5 % (n > 1.96² · 0.1 · 0.9 ÷ 0.05²).
* If 7 % wait, about 625 jumps.

Jumps in one visit are not independent, so bootstrap over visits, not over jumps. Take at least about 30 visits from
`from: user`, under *nearby*, split by series larger or smaller than its window, because that split decides the after-fill
share. No schema 7 report exists yet. They start when PR 919 reaches the served page and readers say yes.

## 5 · Verdict and its scope

**Not known, and now countable.** Schema 6 cannot tell a held jump from one that waited, or place it in the fill. Schema 7
(PR 919) can, for 2 bytes a step and no new timer. In theory the opening fill lasts 0.2–3 s on view frames and 1–15 s on
exact frames across the links of `link-conditions.md`. Four of our five DBT series are larger than *nearby*'s window, so
jumps after the fill can wait in them. Scope: arithmetic on medians of others' link measurements. Coded sizes are known
for one series and scaled for the rest. DBT series only (the ultrasound cines were not estimated). Nothing is timed.
Owed: PR 919's review and merge, then about 30 or more real visits read with `jumps.py`.

## 6 · For the owner, in plain words

We wanted to know how often a reader jumps to an image the page does not have yet, because that is the only time
the server's order matters. Today's visit report cannot say. It records how long each step waited, but not whether the
image was already there, and it keeps the fill's end on a different clock from the steps. The change adds one small mark
to each step: the image was there, it was not there while the first load was still running, or it was not there after
that load. A script counts those marks.

Working it out on paper: the first load takes under 3 seconds for the normal images, even on a slow phone link, and up to
15 seconds when full-quality images are loaded. More important, four of our five breast-tomosynthesis series have more
images than the default setting keeps in memory. In those series, a jump far enough away waits even after the first load.
So the server's order may matter more often than the earlier page assumed. Real visits will tell, about 30 of them or
more. Your call: whether the consent words should mention this mark. I think they need not, because the mark is about
the page, not about you.
