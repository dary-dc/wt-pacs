# PAGE-REFUSAL-SEEN-REVIEW: PR 930, `claude/page-refusal-seen` bc1984871 (2026-12-26)

Blind: this session wrote none of the work. Read against PAGE-REFUSAL-SEEN's brief and plan, and §Reviews.

**Fixtures and limits.** This container: Chromium (Playwright's, SwiftShader), `failure-check.mjs`'s own series
(packed by `pack-series`, served by `series-server` and `server/dev-server.py` on 127.0.0.1), 412 px with touch
(`isMobile`) and 800 px. Behaviour only, no time quoted. No phone, no Safari, no lab host.

## Claims rerun (measured)

* `node client/viewer/screen.test.mjs` on bc1984871: `screen: ok`.
* `failure-check.mjs` on bc1984871 (`cargo build --release` of `pack-series`, `series-server`; both client bundles built): passes.
* The tip's `failure-check.mjs` against the base's page (`screen.js`, `viewer.js` from 24f4441d7): FAIL on exactly the six
  new readings (the mark unseen, the label `AV1 view`, both arms and the late arm, both widths); every other reading passes.
* CI on bc1984871: gate (product), gate (lab), parts, deploy, gate-passed, all `success`. The local `scripts/gate.sh` was not run.

## Mutants redone (measured)

| mutant | killed by |
| --- | --- |
| `refusalMark` gives `why` as written | `screen.test.mjs` |
| the regex's series name not captured | `screen.test.mjs` |
| `LABELS.unpaired` removed | `screen.test.mjs` |
| `if (shown) showQuality(shown);` removed (late redraw) | `failure-check.mjs`, the late arm, 412 px touch and 800 px; the early arm passes, so the late arm is late |
| `refuse()`'s `markEl.textContent = mark.text` removed | `failure-check.mjs`, the dialling arm, both widths |

## Scope of the change

Only `screen.js` (`refusalMark`, one `LABELS` entry), `viewer.js` (`refuse` writes the mark; `pairRefused`, set where the
pair is refused, chosen in `showQuality`), their tests, the failure check, `client/README.md`, the evidence page and the
line doc. Nothing outside the brief. `refusalMark`'s `[\w-]+` is the same set `head.js` admits for `?series=`, so every
name the page can ask is matched. `#quality.unpaired` has no rule: it takes `#quality`'s `#333`, the grey the evidence says.

## Read on the page, 412 px with touch (screenshots here)

* `refusal-412-touch.png`: the red mark at the top, `NOT SHOWN — series absent is not on this server`, on the black page.
  Reads right: the reader is told the series is not there, by its name, without a URL or code. ("series absent" reads oddly
  only because the fixture's name is `absent`.)
* `unpaired-412-touch.png`, `unpaired-late-412-touch.png`: the grey label `AV1 view · no lossless copy to come` beside
  `1 / 8`, no lossless button. Reads right: grey against the working view's green, and it says what will not happen.

## Minors (none blocks; to the row that gathers minors)

* m1: the late arm's hold (`waitForFunction … .catch(() => {})`) lets the metadata through after 20 s with no picture,
  so a slow run would test the early case under the late name without saying so. The redraw mutant shows it was late here.
* m2: `pairRefused` is a second boolean beside `exactConnected`; one pair state (asked, connected, refused) would carry
  both. A simpler form, not a defect.
* m3: merged onto `claude/release-v0` (2c2fc1849) it conflicts in five files, the same five as PR 903 alone (its base,
  not merged); this PR adds only `refusalMark` to an import line already in conflict. It goes in after PR 903, in the
  same gather.

ready to merge: claude/page-refusal-seen, bc1984871 (after PR 903).
