# CHOSEN-QUIC-WEBTRANSPORT-TRIAL-REVIEW, 2026-12-27

Blind review (this session wrote none of the trial) of `claude/chosen-quic-webtransport` at `083ece80a` (PR 1014, into
`claude/app-docs-gather`), against its brief, its protocol (`docs/app/evidence/chosen-quic-webtransport.md` at
`cfed45664`) and the measure queue's §Reviews.

## What was checked, and how

* **Protocol before the run** (read): `cfed45664` (the page, Results "to be written") is committed before `19ef16602`
  (the apps and the workflow); the counted run 51989315224 was started by the push of `c7e52f8b2`. From `cfed45664` to
  `083ece80a` the page changed only in its Results and its plain-words section: the protocol was run as written.
* **The rows recomputed** (*measured* by this review, from the run's own artifacts, downloaded by `gh api`): the
  `demo-series` artifact's `dbts_a1.sbnd` (67 815 143 bytes) parsed by a script of this review's own (the SBND layout of
  `docs/FIXTURES.md`, each codestream checked to open with `FF4F FF51`), not by `verdict.py`: 56 frames, 67 812 443 bytes,
  as the page says. Every fill, asks and change record, Android 7 and iOS 6, holds all 56 indices with each frame's length
  and SHA-256 equal to the bundle's. The committed raw rows are byte-identical to the artifacts' but the two `server.out`,
  which differ only by their ANSI colour codes stripped.
* **The wrong-pin arm read failing** (read): 3 of 3 on each system have `opened: false`, no frame, and the error "invalid
  peer certificate: UnknownIssuer"; each server log has exactly three handshakes aborted with the same words, and the
  right-pin sessions open, so the pin is what decides. The flip is the first byte's low bit (`Arms.kt`, `Visit.swift`).
* **Sessions and ends** (read, `server.out`): Android 7 sessions closed (5 with code 0, 2 "connection lost: closed"),
  iOS 6 (5 and 1), as the page says; the change's `switch.log` reads default network 100, then 101.
* **No Rust of ours in either app** (read): `lab/chosen-quic-webtransport/` holds Kotlin, Swift, Gradle, shell, Python
  and two manifests (580 lines without the two manifests and `gradle.properties`, as the page says). Gradle's only library is
  `dev.moq:web-transport:0.4.0` from Maven; iOS links the release tarball's prebuilt simulator library, its SHA-256
  checked by the workflow. This review re-downloaded both: the tarball is `264b6a41…0293`, the Android AAR
  (`dev.moq:web-transport-android:0.4.0`) is `07cd44d3…21b7`, and the APK's `libweb_transport_ffi.so` is 10 786 864 bytes,
  the AAR's own x86_64 library's size. The product (`server/`, `common/`, `ingest/`, `Cargo.*`, `scripts/`) is untouched.
* **Merge onto `claude/app-docs-gather`** (`863b412e6`), in a scratch tree: clean; every line doc within 12 288 bytes; the
  link check leaves the base's 4 unresolved and no new one. Lab gate on the branch, `scripts/gate.sh --quick --no-browser --parts lab`: OK in 218 s (two steps skipped by name: pydicom/FFmpeg, netem), `gate.log` beside this file; CI's gate did not run (the PR's base is not `claude/release-v0`).

## Blockers

None.

## Minors (no fix row: they change no result; for the gathering row)

* **m1.** The iOS app's `carry` has no 120 s limit, so prediction 4's refutation ("a fill not complete within 120 s") was
  enforced by the app on Android only; on iOS the runner's 600 s bound held. The server's log has every iOS session after
  the first end within 34 s of the one before (a simulator's clock, used only to read the bound, not a time to quote). Nothing
  to do now: the fills completed; a rerun of this tool should give the Swift `carry` the Kotlin one's limit.
* **m2.** `verdict.py` counts a wrong-pin visit refused on any failed dial, whatever the reason; the reason was read above
  and is the certificate's, so the result stands. A rerun should require the certificate error.
* **m3.** The page gives the AAR's SHA-256 under `dev.moq:web-transport:0.4.0`; the AAR is
  `dev.moq:web-transport-android:0.4.0`'s (the first is its POM), and the hash is in no raw row and checked by no build
  step (rechecked here, it holds).
* **m4.** The change arm turned Wi-Fi off between the two fills, with no stream in flight, as the protocol set it; the
  verdict's "kept its session across the default network's change" is for a session idle at the move. A move during a
  transfer is not shown; the Scope line could say so.
* **m5.** Informational: the arm64 library a phone carries is 9 336 240 bytes in the same AAR (read); the page quotes the
  x86_64 build only, and says it is not a shipped app's.

ready to merge: claude/chosen-quic-webtransport, 083ece80a

## In plain words, for the owner

The trial's claims check out. I took the exact series file the test server used, hashed every picture in it myself, and
compared against what both test apps recorded: every picture, in every visit, on both the Android emulator and the
iPhone simulator, matches. The wrong-certificate test really failed for the certificate's reason, and the apps contain
only the outside library as its makers published it, nothing of ours in Rust. Small points to tidy, none changing the
answer: the iPhone app lacked a time limit the Android app had, the network change happened while the connection was
idle rather than mid-download, and one package name is slightly off. The work can be merged as it is.
