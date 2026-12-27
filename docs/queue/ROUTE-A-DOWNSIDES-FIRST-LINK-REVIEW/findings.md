# ROUTE-A-DOWNSIDES-FIRST-LINK-REVIEW: findings

Blind (this session wrote none of the work). Work: `claude/route-a-downsides` 2ae6649696..c4c6bf1e74 (0f4c558956,
d7e4e25edb, c4c6bf1e74), PR 1072 into `claude/app-docs-gather`. Text only; nothing run by the work, nothing run here
but the scripts named. Reviewed 2026-12-27.

## What holds

* **No sentence names the socket as the first version's link.** Every hit of `first version`, `our answer`,
  `loopback`, `WebSocket`, `socket` in `docs/app/evidence/route-a-downsides.md` at c4c6bf1e74 read: items 3, 4, 5, the
  table's rows 3, 4, 4', 5 and the plain words give `page-kept-whole.md` §1 at `c523860f46` (Android shared memory with
  its journal where offered and isolated, else the port; the iPhone the app's scheme; the loopback the fallback on both),
  which matches that section's Recommendation word for word in substance. The loopback's own costs are now under "the
  fallback". Each correction quotes the old words, in the `disk-access.md` §2 form.
* **Each cost sits beside its link.** Item 4 splits link by link: journal, port, scheme, iOS 27's named buffer (marked
  not in the first version, designed not built), the loopback (fallback). Item 5's three terms are put to the first
  version's Android link, as reasons against it, not a change of it, as the brief asks.
* **Android numbers recomputed from the raw rows** (`docs/phone-rows/raw/2026-12-26/links-phone/rows.jsonl` on
  `claude/work-ledger`, the fills window, `ui_thread_s` and `renderer_main_s` over `bytes`/2^30, mean of the rounds):
  journal 0.797 / 0.98, port 1.227 / 1.549, ws 0.069 / 0.089, wt 0.104 / 0.134, shared decode off 1.207; renderer
  0.648 / 1.192, 0.663 / 1.192, 0.569 / 1.247, 0.544 / 1.212, 0.683 / 1.148 — all as the page and *PK* §1 give. The
  ratios hold: 11.6 and 11.0 ("11 to 12"), 17.8 and 17.4 ("17 to 18"); "less processor in all" holds (journal 6.245 /
  30.916, port 8.447 / 33.716 against ws 16.457 / 43.335 s a GiB). `shared` decode on 1.188 is *PK*'s one counted round
  (the rows hold two, 1.188 and 1.148; why one is not counted is *PK*'s, not this page's).
* **iPhone numbers** match `iphone-memory-doors.md` on `claude/iphone-named-buffer-live` 53046e0e63 (§Results table,
  §Verdict: scheme 3.00, `bufferLive16` → `loop16` 1.19, 0.4×, `typeof self.webkit` undefined in a worker), with both
  of that run's review blockers carried as caveats: the frame built per fetch (B2, its 0.5 to 1 ms *theory* quoted
  right) and page alignment on the 626 train (B1).
* **The carrier claim (item 5) holds by reading** `lab/viewer-shell/android/carrier/src/lib.rs` at the branch: the
  page-writable `WRITTEN` word is taken `% self.slots`; with `RECORDS = 4` and `slots = size/16 - 1` the last record
  word is `size/4 - 2`, inside the mapping; `give_back` returns false for a place not held. A page can stall or spoil its
  own frames only (*derived*, as the page says).
* **Merged tree:** a scratch `--no-ff` merge onto `claude/app-docs-gather` 90916d34fe (b712a13d98, not pushed) is
  clean; `docs/lines/app.md` 12 279 bytes, every line doc within 12 288; `scripts/check_links.py` 3 unresolved before
  and after, the same three, none in `docs/app/`. Nothing outside the page and its line doc changed.

## Blockers

None.

## Minors (none blocks; no fix row)

* **m1. *IM*'s figures are not yet on the page it links.** The link `iphone-memory-doors.md` resolves, on this branch
  and on `claude/app-docs-gather`, to a version without run 52155015626, its 3.00 / 1.19 or §The named buffer as a link;
  they are on `claude/iphone-named-buffer-live` (PR 1074, under its fix row). Merge PR 1074 before or with PR 1072, or
  name the branch beside the run. If that rerun moves 3.00, items 4, the table's row 4 and the plain words move with it.
* **m2. "The relay" for the native part.** Item 2 ("the connection, the relay, the page") and §9 ("the relay library in
  Rust") name the loopback form's piece; on Android the first version's is the carrier (*PK* §1, the two designs'
  table). One word each.
* **m3. Run 51923069213 is the kit's.** The table's row 4 gives "S23 sitting, run 51923069213"; that run built the kit
  (its emulator dry run); the S23's rows are on `claude/work-ledger` at `docs/phone-rows/raw/2026-12-26/links-phone/`.
  Item 4's "kit run" says it right.

ready to merge: claude/route-a-downsides, c4c6bf1e74
