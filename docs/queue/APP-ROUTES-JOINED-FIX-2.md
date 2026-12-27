state: done
started: 2026-12-27 07:57 UTC
heartbeat: 2026-12-27 07:59 UTC
by: HsfPFu27
outputs: claude/app-routes-joined, edd4beb06, PR 1064

## Resume

2026-12-27 07:58 UTC: N1, N2 in README at c0a6dd80df; next: line doc, scratch-merge onto claude/app-docs-gather, line-doc size + check_links, PR 1064 body
2026-12-27 07:57 UTC: claimed. Next: the brief.

## Result

N1 and N2 of `docs/queue/APP-ROUTES-JOINED-FIX-REVIEW/findings.md` closed in `docs/app/README.md` on `claude/app-routes-joined` (`c0a6dd80d`; line doc `edd4beb06`), text only, nothing re-run.
N1: a §Results row for React Native with no web view holds the cell's text of `941335e82` l. 174 verbatim (planner and consumer unchanged on a worker runtime, a frame lent from Rust's memory with no copy, painted equal, *measured* behaviour only; never the page's workers, WebAssembly, WebGL or screens, *derived*), its fixtures from `react-native-runs-the-page.md` §11 and §Fixtures (React Native 0.89.1, worklets 0.15.0, webgpu 0.30.0, `client/` at `2c2fc1849`, Android 36 x86_64 emulator under SwiftShader, iPhone 11 simulator iOS 26.2, 56 of 56 in two launches a system, six checks with failing mutants) and what did not run (a phone, any time, the WebAssembly hasher stood in). `grep -c react-native-runs-the-page docs/app/README.md` = 1 (0 at `adf75e17c`).
N2: the plain words list, as the C table's columns read: Swift and Kotlin and our JavaScript on the system's engine possible on both (iPhone interpreted only); Compose, React Native, Flutter on both on a condition; MAUI and all Rust on Android on a condition; not known: MAUI and all Rust on the iPhone, Valdi on both. Corrected in place with the old text quoted.
Minors m1 to m5 touch no changed line: left to the gathering row.
Checks on a scratch merge onto `claude/app-docs-gather` (a fast-forward): line docs within 12 288 bytes (`app.md` 12 272); `check_links.py` 3 unresolved, all on the base (which has 4). The rest of the gate not run; CI did not run.
PR 1064 (draft) body updated. Next: APP-ROUTES-JOINED-FIX-2-REVIEW.
In plain words: the review found that one tested result (React Native running part of our viewer with no web page) had fallen out of the summary page, and that the summary said "possible" for ways the table calls unknown. Both are put right: the result is back with what it ran on, and the summary now says which ways are unknown on the iPhone.
