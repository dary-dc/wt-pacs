# APP-ROUTES-JOINED-FIX-2-REVIEW: findings

Blind review of `claude/app-routes-joined` at `edd4beb06` (PR 1064, into `claude/app-docs-gather`), 2026-12-27, by a
session that wrote none of it. The fix is `adf75e17c..edd4beb06`: `docs/app/README.md` (`c0a6dd80d`, +7 −2) and
`docs/lines/app.md` (`edd4beb06`, one line), nothing else. Text only; nothing was run but the link and line-doc size steps.
Line numbers are the README's at `edd4beb06`.

## What was checked

* **N1.** The new §Results row (l. 269). Its second cell holds the text of `941335e82` l. 174 from "with no web view"
  to "(*derived*, there)" byte for byte (both extracted with `grep -o` and compared). Its fixtures against
  `react-native-runs-the-page.md` §11 (l. 347–437) and §Fixtures (l. 438–449): Android 36 `google_apis` x86_64 under
  SwiftShader's Vulkan and an iPhone 11 simulator on iOS 26.2 (§11 l. 9–10); `client/` at `2c2fc1849` (C1, §Fixtures);
  56 of 56 in two launches a system (C3–C6); six checks with a failing mutant (C1 files, C2 to C6; C1 runtime and C7
  have none); React Native 0.89.1, `react-native-webgpu` 0.30.0, `react-native-worklets` 0.15.0 (§11's corrections,
  §Fixtures); the hasher a module that throws, never called (§11's corrections). The old "viable (*measured*,
  simulator)" is now "yes, behaviour only", inside the page's scope. `grep -c react-native-runs-the-page` = 1; the
  linked file exists. **Closed.**
* **N2.** l. 352–357 against the C table (l. 185–192), column by column: Swift and Kotlin viable both; our JavaScript
  viable both, iPhone interpreted only, its time not known; Compose, React Native, Flutter viable on a condition both;
  MAUI and all Rust on a condition on Android, **not known** on the iPhone; Valdi **not known** both. The plain words
  list the same, the four not-known cells named, the old text quoted as corrected. **Closed.**
* **Nothing else changed.** Every hunk is N1, N2 or the line doc's status line. Minors m1 to m5 touch no changed line
  and are left to the gathering row, as the fix says.
* **Gate steps, on the branch tip (a fast-forward of `claude/app-docs-gather` `863b412e6`).** Line docs within
  12 288 bytes (largest `native.md` 12 284). `scripts/check_links.py`: 3 unresolved (`docs/av1/queue.md`,
  `docs/cloud-queue.md` twice), none in `docs/app/`, all already on the target. The rest of the gate not run; CI not read.

## Blockers

None.

## Minors (to the gathering row)

* **m6.** l. 355: "MAUI and all Rust on Android on that condition" puts both under Compose's "where the toolkit lets
  our picture be drawn"; their cells name other conditions (MAUI a handler's native view hosting our surface, all Rust
  Slint's `unstable-wgpu-30` feature that "may change in future minor releases"). Not wrong, less exact than the table.
* **m7.** l. 269: the first and second cells both open "with no web view"; the second is verbatim by the brief, so
  the gathering row may shorten the first.

Ready to merge: `claude/app-routes-joined`, `edd4beb06`.
