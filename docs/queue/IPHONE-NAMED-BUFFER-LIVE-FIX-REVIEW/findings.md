# IPHONE-NAMED-BUFFER-LIVE-FIX-REVIEW: findings

Blind review (2026-12-27, session `DusdGV95`; the fix's status file names `2wEVCx6T`, the work's `sXU399x3`, the first
review's `JVv1DYRx`) of `claude/iphone-named-buffer-live` at `160eeb6ed` (PR 1074, draft, into `claude/app-docs-gather`),
`git diff 0b08523fe..160eeb6ed`, against the fix's brief, `IPHONE-NAMED-BUFFER-LIVE-REVIEW/findings.md` and §Reviews.

## What holds

* **The frame built once, nothing else in the scheme arm changed.** `lab/` changes only in `Doors.swift` (8 lines) and
  `run.sh` (the mutant list and its comment): `let frame = pattern(MIB, k: 0)` at file scope; `start` writes
  `frame.bin` from it and `webView(_:start:)` answers `frame.bin` with `frame` (`Doors.swift:35,133,202`); the per-request
  `pattern(MIB, k: 0)` is gone. The only other change is `case "write-live": if mutant != "stale" { live?.writeB() }`
  (`:170`). `page/` and the workflow are unchanged. No simpler form: one value moved, nothing added.
* **The amendment before the counted run.** `41f25f202` (committed 19:57:07 UTC, docs only, so outside the workflow's
  `paths`) is the parent of `79a59ef93`, the head of run 52163219143, created 19:57:22 UTC by the push (`gh api`); the
  run is the first and only one after it (branch runs: 52153548953, 52155015626, 52163219143). The amendment's own
  heading reads 19:57 UTC and `41f25f202`.
* **The raw rows are the run's.** The committed `rows.jsonl`, `progress.txt` and `webkit.txt` are byte for byte the
  run's artifact `named-buffer-live` (downloaded 2026-12-27). 118 counted rows and 38 for each of `native`, `page`, `stale`.
* **The table recomputes from the new rows** (medians of five rounds, ms for 16 MiB ÷ 16): scheme 18 → 1.12; `live`
  `loop16` 19 (get 7, convert 12) → 1.19 (0.44 + 0.75); `heap` `loop16` 21 (6, 16) → 1.31 (0.38 + 1.00); `latin1` 23 →
  1.44; page's string 54 → 3.38; WebAssembly import / builtins 49 / 44 → 3.06 / 2.75; `encodeInto` 108 to 140 → 6.75 to
  8.75; copy 3 → 0.19. Round ranges: scheme 11 to 29 (0.69 to 1.81), `live` 15 to 25 (0.94 to 1.56). P7 (scheme under
  the buffer's fastest exact arm, 1.12 < 1.19) holds by one 1 ms step; P8 (2.0 to 2.5) refuted, the scheme under
  `loop16`. Off the main thread: `rtc-send` 4 of 5, as written.
* **The new mutant read A where predicted.** `stale`: `live` and `liveOff` `before: A`, `heldAfter: A`,
  `freshAfter: A`; the unmutated rows A, B, B. It is m2's mutant: `write-live` writes nothing.
* **B1's words against both tags** (raw files from WebKit's public repository, 2026-12-27). `WebKit-7625.2.8.10.7`:
  `WKUserContentController.mm:262-263` `if (isInReadOnlyRegion(dataSpan))` /
  `sharedMemory = WebCore::SharedMemory::wrapMap(dataSpan, WebCore::SharedMemoryProtection::ReadOnly);`;
  `SharedMemoryCocoa.mm:196` `mach_make_memory_entry_64(… VM_PROT_IS_MASK | MAP_MEM_VM_SHARE | MAP_MEM_USE_DATA_ADDR …)`.
  `WebKit-7626.1.17.10.8`: `:263` `sharedMemory = WebCore::SharedMemory::wrapMapWithZeroedEdges(dataSpan);`;
  `SharedMemoryCocoa.mm` `if (start == interiorStart && end == interiorEnd)` / `return wrapMap(data, Protection::ReadOnly);`,
  else `mach_vm_remap(…, mach_task_self(), interiorStart, true, …)` and two `memcpySpan`s. The rule (start and length
  multiples of `vm_page_size`), "live on 625 (*measured*), a snapshot from 626 by source (*derived*)" stands in
  §Verdict, §The named buffer as a link, P1's verdict, §Doors and both corrections of `link-share-or-pass.md`, old words
  quoted. m1: `Configurations/Version.xcconfig` at the 625 tag has the quoted lines 24-28, 54, 57.
* **Every copy of the old 3.00 restated.** `git grep` of `docs/app`, `docs/native`, `docs/client`, `docs/lines`: the
  scheme's 3.00 and "0.4×" remain only as quoted old words; `leanest-link-on-the-iphone.md` S4 and `routes-compared.md`
  K-c2 carry 1.12 with run 52163219143; `docs/app/README.md` quotes no figure. Line docs within 12 288 bytes at
  `160eeb6ed` (`claude/app-docs-gather` `90916d34f` is its ancestor, so the merge is the branch itself).

## Blockers

None.

## Minors (wording; none blocks; for the gathering row)

* **m1.** The new "× copy" column divides rounded figures (1.12 / 0.19 = 5.9), where the old column divided the raw
  ms (48 / 3 = 16.0): from the rows the scheme is 18 / 3 = 6.0×, `heap` 7.0, `latin1` 7.7, page's string 18.0,
  WebAssembly 16.3 / 14.7, `encodeInto` 36 to 47. "16.0× then 5.9×" mixes the two; within one clock step.
* **m2.** `ways-into-an-app.md:924` still reads "a frame in read-only memory is mapped, not copied, in both forms", with
  no word on alignment; B1's rule (page multiples; an unaligned span a copy-on-write snapshot from 626) has not reached
  it. Not in the fix's list; one clause.

Not run here: the gate (a review; nothing merged, nothing changed on the branch); CI ran no check on `160eeb6ed`.

ready to merge: claude/iphone-named-buffer-live, 160eeb6ed
