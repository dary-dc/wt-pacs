# APP-FRAMEWORKS-FIX-REVIEW: findings

Blind review of `claude/app-frameworks` at `67bb35c3d` (draft PR 671 into `claude/release-v0`, open, not merged), the fix
of `docs/queue/APP-FRAMEWORKS-REVIEW/findings.md`, read as the diff `1cf44dde3..67bb35c3d`, 2026-12-23, by a session that
wrote none of the page, the review or the fix. Read only: nothing built or run but the docs checks named below.

## Each finding, in the text

* **B1 closed.** §The answer's first item now reads "one route only where the page can be served on the app's own
  scheme", with `ios-shell.md` i3, i4 as the measured ground; per framework: Compose holds the WKWebView (A23), Flutter
  through flutter_inappwebview's `resourceCustomSchemes` (A26, community; first-party **not read**), React Native's package
  names none (A1, A25: **not found**), so `file://`, `https` (relay blocked) or a native module of ours. §2 (host and
  parts), §4 (host), §5 (new row "the app's scheme reachable (iOS)", and the derived line under the table), §6 (the trial
  decides for a thin app, Compose and Flutter; React Native needs a module or a `file://` run first) and "Eliminated: none"
  with the module named a cost, not a hard constraint: every place the review named.
* **M1 closed.** Expo DOM components in §The answer, §2 host and browser, §5 browser row and the owner's paragraph; its
  `file://` release builds tied back to the same unrun question.
* **M2 closed.** react-native-webgpu in §2 interface and the §5 paint row, labelled community, `r16uint` theory and
  **not found** in the package. Re-read: the README (main, 2026-12-23) names no format (0 hits for `r16`, `format`).
* **m1 closed.** Flutter's copy relabelled theory in §4 and §5; the three pixel formats of A29 named (`32BGRA` and two
  8-bit 4:2:0); the window and level stated as applied before Flutter sees the frame.
* **m2 closed.** Kotlin/Native C interop "in Beta" (A30) beside UniFFI in §3 and the §5 row.
* **n1 closed, its count slightly off (n1 below).**

## New quotes at their sources

A25–A30 re-fetched 2026-12-23 01:14 UTC and matched by script after removing markup: 10 of 11 quoted strings match as
written (A25's file-scheme sentence; A26's "List of custom schemes that the WebView must handle" with
`IOSPlatform(available: "11.0")` on the same `resourceCustomSchemes` field; A27's three sentences but one; A28's
tagline; A29's sentence and `kCVPixelFormatType_32BGRA`; A30's "The C libraries import is in Beta"). A25 holds the word
"scheme" twice, both for `file`, and no `WKURLSchemeHandler` (0 hits): the **not found** holds for the source named.

## Nothing else changed

The diff touches `docs/native/evidence/app-frameworks.md` and `docs/lines/native.md` only; every hunk maps to a finding,
to the dated correction note at the page's head (`CLAUDE.md` §Docs: corrected in place), to the labels and sources
lines, or to the owner's paragraph. Nothing is eliminated. `docs/native/design.md`'s one line on the survey (line 62,
the interface keeps our Rust and none the page) is untouched by the correction and still true. No queue, campaign or
private name in the page. `scripts/check_links.py` on the fixed tree: the same 3 unresolved links as on `1cf44dde3`, none
in the changed files; `docs/lines/native.md` 9 522 bytes (limit 12 288); `check_personal_paths.sh` clean. The full gate
was not run (a text-only change; CI runs no gate on this branch).

## Nits (none blocks)

* **n1.** §0 "4 460 in all its files": at `524e57ed0` `client/viewer`'s 32 files are 4 501 lines; 4 460 is its `.js`,
  `.mjs` and `.html` files (all but `run_check.sh`, 41). The 1 453 holds. The count came from the first review.
* **n2.** A27's "serializable props ( number , string , boolean , null , undefined , Array , Object )": the source reads
  "(number, string, boolean, null, undefined, Array, Object)", each type in code markup; the spaces are the markup's,
  the words match.

## Verdict

No blocker: B1, M1, M2, m1, m2 and n1 are closed in the text, the new quotes match at their sources, nothing else
changed. ready to merge: claude/app-frameworks, 67bb35c3d. Not merged here (into `claude/release-v0` by the coordinator,
queue-network-change §Merges).
