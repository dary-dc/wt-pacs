# IPHONE-NAMED-BUFFER-LINK-FIGURES-REVIEW: findings (2026-12-27)

Reviewed blind (this session wrote none of it): `claude/iphone-named-buffer-live` `ec181ebbf3` and `3a03c25b71` (PR 1074), against the
brief, the row's plan, and PR 1080's page (`claude/iphone-named-buffer-link` `107474ddc1`) with run 52171714477's rows.

## What was checked

* **The figures, recomputed from the raw rows** (`runs/52171714477-2e610df49-ios27/rows.jsonl` on PR 1080, a script of this review's, not the
  page's tool), *measured*, iOS 27.2 simulator, one job, three rounds: the bridge's (string + pass) ÷ bytes for buffer-slots 3.088, 3.002, 2.490 ms a MiB
  ("2.5 to 3.1" holds); the meter's busy ms a MiB, buffer-slots ÷ scheme 31.024 ÷ 33.647 = 0.922 and 25.454 ÷ 28.591 = 0.890 ("0.89 and 0.92"
  holds); buffer ÷ scheme 1.628 and 1.922 ("1.6 to 1.9" holds); round 2 left out, the scheme's fill short (28 of 56), as the page says.
* **Each figure beside its run and its measure:** all seven additions name run 52171714477, the iOS 27.2 simulator, one job, *measured*, the
  bridge's clock for the pass and the meter for the main thread, and PR 1080's page. The places: `iphone-memory-doors.md` P7, the leanest by
  copies, §What it changes, §The named buffer as a link, §Not done, the plain words; `routes-compared.md` K-c2; `leanest-link-on-the-iphone.md` S4.
* **Nothing rewritten:** a word diff of `docs/app` deletes only two closing brackets, moved past the added clause (§The named buffer as a link;
  K-c2). The line doc drops "by time" from its own line (the work ledger, not evidence).
* **The grep** (`grep -rn "1\.19\|0\.4" docs/app`): 1257 hits now (1256 plus the plain words' new "1.19 above"); every hit of the buffer's figure
  has its beside-note, but the §Results table, which keeps its own runs' figures. `docs/native` and `docs/client` hold no figure of this arm.
* **`check_links.py`:** 3 unresolved before and after, the same 3, none this change's.
* **Scratch merges:** onto `claude/app-docs-gather` (PR 1074's base) clean, every line doc within 12 288 bytes (app.md 12 286); onto
  `claude/release-v0` five code files conflict, PR 1074's own, line docs within size.
* **Gate:** `scripts/gate.sh --quick --no-browser --brief` stops at its prerequisites here (no built `transport_wasm_bg.wasm`); CI has no check
  run on `3a03c25b71`.

## Blockers

None.

## Minors (wording; for the gathering row, no fix row of their own)

* **m1.** The heading `## The named buffer as a link (*theory*, from the run and the source; not tried)` still says "not tried"; §Not done now
  says it was tried. A beside-note on the heading, or in its first line, is owed.
* **m2.** The seven links to PR 1080's page are absolute URLs into `claude/iphone-named-buffer-link`; `check_links.py` does not check them, and
  once the two branches meet they want to be relative.
* **m3.** P7's added clause "the tie with the scheme holds for the slotted form" drops the source page's *provisional* and "not shown lower";
  "inside the rounds' spread" is kept. §What it changes carries *provisional*.
* **m4 (PR 1080's page, not this change).** Its table gives scheme round 1 as 33.7 and buffer round 3 as 55.0; the rows give 33.647 and 54.947
  (rounded twice). The ratios are unaffected.

ready to merge: claude/iphone-named-buffer-live, 3a03c25b71
