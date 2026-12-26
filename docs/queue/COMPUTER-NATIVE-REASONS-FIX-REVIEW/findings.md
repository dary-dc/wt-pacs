# COMPUTER-NATIVE-REASONS-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/computer-native-reasons` `440bf7c44` (PR 926, draft, into
`claude/app-docs-gather`) against COMPUTER-NATIVE-REASONS-FIX's brief and B1 of
`docs/queue/COMPUTER-NATIVE-REASONS-REVIEW/findings.md`. Reading only, 2026-12-26. Diff `0f00d6127..440bf7c44`: the evidence
page and `docs/lines/app.md`, nothing else.

## Recount of §1's three columns (*read*, at `aa62b4f8d`, `git ls-files <dir> | xargs cat | wc -l`)

| part | page says | recount (all tracked files) | recount, binaries and notices out |
| --- | --- | --- | --- |
| `client/view` | 3 297 | 3 449 | 3 297 |
| `client/viewer` | 4 942 | 4 942 | 4 942 |
| `client/paint` | 1 781 | 1 781 | 1 781 |
| `client/telemetry` | 2 403 | 2 434 | 2 403 |
| `client/decode` | 3 334 | 11 924 | 3 233 (the page's 3 334 keeps `xxh3.wasm`, 101 "lines" of binary) |
| downloader, cache, consumer (+ tests, OPFS stand-in) | 4 740 | 4 740 | 4 740 |
| the page, total | about 20 500 | — | 20 396 |
| `client/native` | 3 480 | 3 480 | 3 480 (no lock file in it) |
| `lab/compose-app/core`, `rn-app/core`, `flutter-app/core` | 590, 480, 597 | 590, 480, 597 | same |
| `common` | 955 | 955 | 955 |
| `.github/workflows` | 36 files, 4 666 | 36, 4 666 | same |

Every count holds within the page's own "a few hundred" note. B1's three asks are met: the answer, table row 1, §1's
verdict, the Verdict and the owner's summary are scoped to the page-kept form; §1 has the three columns of
`docs/app/decision.md` §4; the condition is stated and added to "what would reopen it". m1–m5 are done as asked.
Nothing outside the brief changed.

## Blocker

None.

## Minors (gathered by APP-STUDIES-GATHER)

* **M1 (a number, fix it in the gather).** The answer (l. 16–18), §1's verdict (l. 91–92), the Verdict and the owner's
  summary say "with native screens **or a native decoder and painter**, a browser on computers is a second viewer of
  about 20 000 lines". The page's own table says otherwise for the middle form: with the decoders native the browser's
  own code is `decode`, about 3 300 lines (decision.md §4: "two decoders to keep"); with the painter native too, about
  5 000 (`decode` + `paint` 1 781). About 20 000 is the native-screens form only. The wording came from B1's suggested
  fix. One clause each: "with native screens, a second viewer of about 20 000 lines; with native decoders, a second
  decoder of about 3 300 (with the painter, about 5 000)". The verdict's direction does not move: outside the page-kept
  form the browser on computers costs code, and reason 1 argues for one form everywhere.
* m2. `decode` 3 334 counts `xxh3.wasm`; 3 233 without it, the page 20 396 (above).
* m3. "the browser jobs and the web-view jobs (36 workflows, 4 666 lines)" is every workflow, not only those jobs
  (carried from the first version and from the first review's count).

## Checks

* Scratch merge of `440bf7c44` into `origin/claude/app-docs-gather` (`--no-ff`): clean; every line doc within 12 288 bytes
  (`docs/lines/app.md` 6 293); `scripts/check_links.py` 3 unresolved before and after, none in the changed files (the
  same three on the target's tip). The rest of the gate not run (docs only; this container has no client build); CI ran
  nothing on `440bf7c44` (no check runs on it, a PR into `claude/app-docs-gather`).

## Verdict

ready to merge: claude/computer-native-reasons, 440bf7c44. Not merged (the row's rule).
