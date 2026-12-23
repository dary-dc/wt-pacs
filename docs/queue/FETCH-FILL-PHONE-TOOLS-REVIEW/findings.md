# FETCH-FILL-PHONE-TOOLS-REVIEW: findings (2026-12-23)

Blind review of PR 730, `claude/fetch-fill-phone-tools` at `8d972e6dd` (draft, into `claude/frames-over-http3-design`), against
its brief (`docs/queue-measure-2026-12-22.md` §FETCH-FILL-PHONE-TOOLS), its plan (its status file) and §Reviews. This session
wrote none of it. **Not ready to merge: two blockers; fix rows appended.**

## What was checked, and held

* **Scope.** The diff touches the workflow `android-emulator-fetch-fill-phone.yml`, `frames-over-http3.md`, `docs/lines/transport.md`,
  `fetch_fill_phone.sh`, `fetch_fill_server.sh`, `handover.py`, `handover_test.py` and the dry runs' rows: no product code, the lab build only.
  The workflow: push to its own branch only, `paths-ignore: docs/**`, `permissions: contents: read`, no secret, actions pinned by commit.
* **Pre-registration.** §The phone cell pushed at `631dbd79e`; amended at `ef32befbb`, `a6fda72ac` (reading), `8580b279d` (the wait for
  cellular), all before any phone run; no counted run exists. The sitting must cite the commit the fix review passes as its protocol.
* **The brief's arms.** `built`, `built&change=redial`, `built&change=recycle`, `fetch-fill`; (b) read against the best (a) arm of the sitting,
  paired by round, as FRAMES-OVER-HTTP3-DESIGN-REVIEW's B1 asks. The Williams square checked (*derived*): each arm once a place a square
  and each ordered pair once as a successor (12 of 12). The noise rule is `network-change.md` l. 422, verbatim:
  "a median's standard error is taken as `1.25 · sd / √n` ... when the threshold lies within two standard errors ... 'not decided at this n'".
* **Rows recomputed** (third dry run, `2026-12-23-phone-dry-3/`): 32 of 32 tries with 60 frames; the fill `moved` 16 of 16, in flight at each;
  19 of 32 drops void (16 of them tries that started after the 90 s wait with cellular still up, 3 where cellular came up after the try's
  start); every row names `com.google.android.googlequicksearchbox` as holder but one; rounds 0 and 1 in the square's order. `handover.py
  trial` rerun on the rows reproduces `trial.txt` byte for byte ("not decided at this n", 2 paired rounds). The reach check: Wi-Fi went before
  each wire's first frame; `built` re-dialled once onto mobile and got its 10.
* **Derived numbers** recomputed: sd 1.1/2.85 = 0.39 s, paired 0.55 s, SE at 8 = 0.24 s, so "under about 0.5 s not decided" and "0.3 s needs
  about 23" hold; 131 kB/s = 1.05 Mbit/s; 18.5 s x 131 kB/s = 2.4 MB a try before a frame resent and QUIC's overhead (n1).
* **Tests**: 66 pass. **Line doc** on a scratch merge onto `claude/frames-over-http3-design` and onto `claude/release-v0`: transport.md
  12 285 B, within 12 288 (release.md's 12 676 B is the base branch's, not this PR's); comment budget ok; `check_links.py` adds no unresolved path.
  `scripts/gate.sh` not run here (no wasm-pack in this container).

## Blockers

**B1. The sitting can spend its hour with most drops void and nothing tells the owner.** The third dry run named the holder of cellular and
voided 19 of 32 drops; the page's answer is that "a named app is closed by hand between tries", but `fetch_fill_phone.sh` neither stops nor
asks: `handover.py run --cellular-down-s 90` waits 90 s, writes the holder into the row, and starts the try. The holder on the emulator is
the Google app, which the S23 also carries; whether it holds cellular there with `mobile_data_always_on` 0 is not known (*theory*, unread).
If it does, the sitting yields a "void" or "not decided" verdict from a full hour and up to 85 MB, plus up to 48 min of waits (32 x 90 s)
that the page's "about 1 h" omits. Action: the phone script, after the reach check, reads the holders (`emulator_networks.py holders`) and
stops before any round naming them, as the reach check stops; during the rounds a try that starts with cellular up prints its holder to
the driver's console; and the page says what the sitting does then (stop and close the app, or a cap on void drops after which it stops).
The emulator rerun with the holder disabled first, as the emulator cell did, so that a clean dry run shows 8 paired rounds read end to end.

**B2. The clauses that decide the phone's verdict are not guarded by a test.** Mutants redone on `handover.py` at `8d972e6dd`
(13 in all; 6 killed):

| mutant | tests |
| --- | --- |
| the noise rule's `abs(median) <= 2 * se` to `<= se` | 66 pass |
| `trial`'s wait added `s - base` to the raw silence `s` (dry run 1's first fault, "fixed ... with a test that fails without it") | 66 pass |
| `trial`'s `drop_void` from `drops.jsonl` to `False` (the third fault's voiding, same claim) | 66 pass |
| "more than half" died or fell back: `lost * 2 > len` to `>=` | 66 pass |
| "not shorter in more than half": `> len(diffs)` to `>=` | 66 pass |
| `--order`'s rounds split on `;` dropped; `run`'s `cellular_down` call dropped | 66 pass each (the dry rows show both work) |

The code is right today (the rows reproduce, the reading matches the page), but the result's "tests each mutated" does not hold, and the
two faults the dry run found are guarded only in the helpers, not where `trial` uses them. Action: a test of `trial` end to end on small
files (wait added = silence less the usual gap; a drop marked void in `--drops` neither paired nor counted); a test at the noise rule's
edge (a median difference between 1 and 2 standard errors reads "not decided"); tests at exactly half for both counts, with the page saying
what a 4-4 split reads; one for `--order`; each mutant above seen to fail.

## Minor

* **m1.** "The phone put back as found": `restore` deletes `/data/local/tmp/chrome-command-line` and clears the debug app rather than
  restoring what was there; save and restore both, or the page says "flags file removed, debug app cleared".
* **m2.** With an even n the two clauses can disagree: a median difference beyond two standard errors below nought with exactly half the
  rounds shorter reads "refuted". Fold into B2's half-split wording.

## Nit

* **n1.** 2.4 MB a try before resend and overhead makes "at most 2.5 MB" tight; the 85 MB total holds by rounding.

## Fix rows

FETCH-FILL-PHONE-TOOLS-FIX (B1, B2, m1, m2, n1 on `claude/fetch-fill-phone-tools`, PR 730 updated, one clean emulator dry run) and its
review FETCH-FILL-PHONE-TOOLS-FIX-REVIEW, appended to `docs/queue-measure-2026-12-22.md`; PHONE-SITTING-3-SHEET now also needs the fix
review, so the sheet is written from tools that passed.
