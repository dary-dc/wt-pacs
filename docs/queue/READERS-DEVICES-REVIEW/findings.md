# READERS-DEVICES-REVIEW: findings

Blind review (this session wrote none of it) of `claude/readers-devices` at `f10a295e8` (draft PR 825 into `claude/release-v0`),
2026-12-24, against READERS-DEVICES's brief in `docs/queue-measure-2026-12-22.md` and that file's §Reviews.

## What was checked, and how

* **Sources re-read 2026-12-24** (each fetched; the two trade-press pages that refused the author were not retried):
  StatCounter mobile worldwide (72.06 / 27.92) and Europe (62.71 / 37.27), desktop North America (Windows 65.21; OS X 19 +
  macOS 6.99 = 25.99, *derived*, the page's 26.0); the three PMC papers (China, Iran, Turkey); WebKit's Safari 13 post
  (dated 2019-12-20, sentence verbatim); Safari 26.0 release notes (2025-09-15, sentence verbatim); Apple's App Store page
  (June 7, 2026: 79 and 86 for iPhone, 68 for iPad, figures printed without "%"); the browser-based RIS/PACS sheet
  ("Windows 11 (24H2+) / macOS 15+", "Google Chrome (Latest)", v1.0 of 29 September 2026). Every figure the page quotes
  from these matches. Not re-read: the other four StatCounter regions, the 34.1.7 requirements PDF, the two 403 pages.
* **The brief, item by item:** three populations kept apart (people at large, physicians, radiologists); seven regions, none
  singled out; workstations; iOS versions; §What no source covers; what the reports record and the one command; the plain
  sentences at the top with the 30 / 50 / 70 % cases. All present. No customer, place or person named (§Names of the
  brief; see m4 for vendors in addresses).
* **Code:** `deploy/visit_devices_test.py` passes (4 tests). Eight mutants of `deploy/visit_devices.py` redone (the
  last-line rule flipped and dropped, the `user` filter widened, the unread count, the phone/computer split, the share's
  divisor, the team count, the major) — each fails the test. The fields read (`visit`, `sent`, `from`, `device.system`,
  `.engine`, `.major`, `.mobile`) are what `client/viewer/telemetry.js` `reportOf`/`deviceOf` send, each send a full report
  (`client/viewer/viewer.js` `report()`), `sent` counting up; the line shape is `server/src/transport/reports.rs`'s `Kept`.
  No simpler form found: the script is one pass, a dict and two `Counter`s.
* **Nothing outside the brief changed:** six files, all the command, its test, its gate step, its README line, the
  evidence page and the line doc. Comment budget ok. `claude/release-v0`'s tip is an ancestor of `f10a295e8`, so the
  merged tree is the branch; every line doc within 12 288 bytes there.
* **Gate:** `scripts/gate.sh --quick --no-browser` in this container stops at its prerequisites (no
  `client/transport/wasm/pkg`, no wasm toolchain here; not installed, per the procedure). CI's gate: pushed as
  `claude/release-readers-devices-review` = `f10a295e8`; its run is in the Result.

## Blockers

None.

## Minors (doc wording; gathered by the file's closing row, no fix row)

* **m1. Two denominators unstated.** China: the 48.7 % and 47.8 % are of the 113 GPs who owned a phone (55 and 54), not
  of the 125 surveyed, though its abstract says "of GPs". Iran: the 67.7 % and 25.8 % are of 62 smartphone owners among
  the 65 respondents. The page gives 125 and 65 only.
* **m2. The Turkish table's two numbers are not named.** The paper's Table 1 (n = 176) is "Android 69 (39)", "iOS Apple
  61 (35)"; the page says "69 (39 %) and 61 (35 %)" without saying which is which.
* **m3. `docs/app/` has no `design.md`.** The brief named the path, so this is not the author's fault, but CLAUDE.md §Docs
  wants a result to move one line of its subject's `design.md`; the open question (which phone first) has its only home in
  `docs/lines/native.md` §Waits for the owner, a work file that by §Docs holds no results, and that line carries one ("a
  quarter to three quarters"). For the coordinator: name the design that owns *which platform first*.
* **m4. Vendors' names in two addresses.** The text avoids them ("a commercial PACS/RIS", "a browser-based RIS/PACS"), but
  both URLs carry the vendor's name. The brief asks every source "quoted with its address" and the public-repository rule
  asks for no vendor names; these collide. For the coordinator, not changed here.
* **m5. The count's selection is not named as a limit.** §Our own readers says a report is sent only by a reader who chose
  *Send*, and that it counts visits, not readers; it does not say that those who choose *Send* may not be the readers at
  large, so the 30 / 50 / 70 % reading from it is of consenting readers' visits.
* **n1.** A line whose report has no `device` object lands in `unknown / computer`; `computer` is asserted without
  evidence. Every schema's report carries `device` (it is in `reportOf` from telemetry's first commit), so it needs a
  hand-made line to arise.

## Verdict

No blocker. The defect the page found in the count (iPad as Mac, iOS 26 as 18) already has its fix row and review
(REPORT-APPLE-DEVICES, -REVIEW) in the queue file. Ready to merge: `claude/readers-devices`, `f10a295e8`.
