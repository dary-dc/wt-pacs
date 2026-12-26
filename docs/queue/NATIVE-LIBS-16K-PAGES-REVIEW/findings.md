# NATIVE-LIBS-16K-PAGES-REVIEW: findings (2026-12-26)

Reviewed: PR 938, `claude/native-libs-16k-pages` at `f09fd54b0`, into `claude/app-docs-gather` (merge base `aa62b4f8d`, the target has not moved).
No blocker. Ready to merge: `claude/native-libs-16k-pages`, `f09fd54b0` (the row says not merged; nothing merged here).

## What was checked

* **Sources.** Every quotation of the evidence page's §What the platform says was found verbatim on
  `developer.android.com/guide/practices/page-sizes` as served 2026-12-26 (the store's rule and date, the NDK r28 default,
  the r27 flags, AGP 8.5.1, the RELRO conditions, the backcompat conditions, the notice, the 16 KB system images).
* **The RELRO rule against the loader.** bionic `linker/linker_phdr.cpp` (main, read 2026-12-26),
  `_phdr_table_set_gnu_relro_prot`: "We're going to be over-protective here and put every page touched by the segment as
  read-only", with `seg_page_end = page_end(phdr->p_vaddr + phdr->p_memsz)`; `_extend_gnu_relro_prot_end` extends it only
  when RELRO covers a whole LOAD, to that LOAD's own padding. So the check's rule (no writable LOAD byte in
  `[relro_end, page_end(relro_end))`) is the loader's, and graphics-path 1.0.1 passing is right (*theory, from the source*).
* **Test and mutants.** `aligned_16k_test.py` green; 12 mutants redone here, 10 killed, 2 survive (`mutants.txt`): m1, m2.
* **Raw rows.** Each line of the page's Results table recomputed from `native-libs-16k-pages/` (check outputs, log lines,
  `pageSizeCompat`, verdicts, the control's screenshot showing the notice). Runs read by `gh api`: 51854051442 success at
  `9e673db6c` (all five jobs), 51849472681 at `7945c09f6` (compose failed, the three others success, as the page says).
  Each job asserts `getconf PAGE_SIZE` = 16384 before its visits.
* **NDK lines.** No `27.x` NDK remains in a job that builds a trial's library on this branch; each such job and each
  trial's `run.sh` runs the check before install. Nothing outside the brief changed (gate step, line doc, one README line).
* **Simpler form.** The NDK raise in place of the flag is the simpler one the page's source names; a Python reader in
  place of `readelf -l` needs no binutils in each job. The 511-line workflow is a one-off lab run reusing each `run.sh`.
* **Gate.** `scripts/gate.sh --quick` stops at its prerequisites here (no `wasm-pack`; not installed, per the procedure);
  its repo steps run one by one (`steps.log`): comment budget, line-doc size, the 16 KB test, personal paths pass;
  `check_links.py` has the same 3 unresolved links on the base `aa62b4f8d`, not this change. CI's gate did not run (the
  PR is not into `claude/release-v0`).

## Minors (none blocks; for the end-of-file minors row)

* **m1** (test gap): a stored library at a 4 KB but not 16 KB offset is not in the test, so the rule reverted to 4 KB
  passes it; that is the source's own case ("uncompressed ELF files that are 4 KB ZIP aligned"). The code is right.
* **m2** (test gap): the exit-status test puts the bad library last, so `bad = bool(found)` (the last library decides)
  passes it. The code is right.
* **m3** (wording): `docs/app/README.md`'s new line says "built by NDK r28"; Tauri builds with the runner's NDK 30, and
  the lean ring and the all-Rust app are not yet so (NATIVE-LIBS-16K-BRANCHES). "r28 or later", and scoped to the trials
  on this branch.
* **m4** (scope wording): the verdict's "x86_64 run, arm64-v8a read" holds for Compose only; React Native's, Flutter's and
  Tauri's jobs build x86_64 alone, so their arm64 libraries are not read (*derived* aligned: the same NDK). The check in
  each `run.sh` reads whatever ABI a later build makes.
* **m5** (outside the brief, nothing to be done here): `switch-client-android.yml` builds the phone-side switch client, an
  executable outside any APK, with the newest `ndk/27.*`. Whether it runs on a 16 KB phone is not read (*theory*: a
  4 KB-aligned executable can fail there). Not a library of a trial and not the product; it matters only if the lab runs
  it on a 16 KB phone again.
