state: done
started: 2026-12-25 21:12 UTC
heartbeat: 2026-12-25 22:32 UTC
by: mEkZR2Ve
outputs: claude/native-libs-16k-pages f09fd54b0, PR 938

## Resume

2026-12-25 22:22 UTC: 9eb0fc34b, draft PR 938 into claude/app-docs-gather; fix row NATIVE-LIBS-16K-BRANCHES appended (a0b01b919). Waiting on the tauri job of run 51849472681, then fill TAURI_RESULT in the page and done.
2026-12-25 22:20 UTC: raw rows committed. Run 51854051442 compose: r28 libs aligned, control (r27) refused by name and shown PageSizeMismatchDialog (pageSizeCompat=4), fixed 0 and 4/4 visits pass. Tauri job still running in 51849472681. Next: page results, README line, line doc, PR.
2026-12-25 21:58 UTC: fd: run 51851699063 compose: ours aligned on r28 (core, decode, x86_64+arm64), JNA aligned; graphics-path 1.0.1 flagged by a too-literal RELRO rule (its RELRO padded past its LOAD, next RW LOAD on a later page); rule fixed, tested, mutated, pushed; next: the new run's compose job (control + 16 KB launch + visits).
2026-12-25 21:38 UTC: b39607619 pushed: run 51851699063 (compose with control); run 51849472681: react-native and flutter on the 16 KB image, every .so aligned, 4/4 visits pass each; tauri still running. Next: evidence page, README line, line doc, PR.
2026-12-25 21:34 UTC: run 51849472681: compose failed at the arm64 decoders (script path), fix committed locally, pushed once react-native/flutter finish (cancel-in-progress). Gate --quick red on base's 3 check_links lines, not this change.
2026-12-25 21:18 UTC: 7945c09f6: NDK r28 in 6 workflows + rn build.gradle, check in each run.sh/workflow, native-libs-16k.yml pushed (CI run started). Next: gate --quick, wait for run, evidence page docs/app/evidence/native-libs-16k-pages.md, line doc, PR into claude/app-docs-gather.
2026-12-25 21:16 UTC: 444bad60c: lab/devices/aligned_16k.py check + test (mutated). Next: NDK r28 in every Android job, the check step, new workflow native-libs-16k.yml (builds + 16 KB emulator run of Compose), evidence page.
2026-12-25 21:12 UTC: claimed. Next: the brief.

## Result

Done. Cause: every Android job that built our libraries (Compose, React Native, the phone's kit) used NDK 27.1, which defaults to 4 KB pages. Measured: the r27 control's LOADs are all at 0x1000.
Fix: NDK 28.2.13676358 (Flutter's already) in six workflows and in the React Native project; no flag added. `lab/devices/aligned_16k.py` runs before each install in every trial and fails by the library's name; its test is in the gate, and four mutants failed it.
Run `native-libs-16k.yml` on android-36 google_apis_ps16k x86_64 (PAGE_SIZE 16384), behaviour only:
- Compose r28: 8/8 libraries aligned (ours, JNA 5.17.0, graphics-path, x86_64 and arm64), no PageSizeMismatchDialog, pageSizeCompat=0, 4/4 visits exact.
- Compose r27 control: refused by name, the notice on screen, pageSizeCompat=4.
- React Native 12/12 aligned, Flutter 4/4, Tauri aligned (NDK 30); their visits pass as on the 4 KB image.
- A too-literal RELRO rule first refused graphics-path 1.0.1. Corrected to the loader's rule and tested.
Page: docs/app/evidence/native-libs-16k-pages.md, plus a line in docs/app/README.md; draft PR 938 into claude/app-docs-gather.
Gate --quick --no-browser stops at check_links on three links that fail the same way on the base aa62b4f8d; CI's gate did not run.
Appended: NATIVE-LIBS-16K-BRANCHES and its review (the lean ring's NDK 27.1, the all-Rust app's unchecked Skia).
The phone's A3 costs could move, since Compose ran in compat mode there (theory, not measured).
