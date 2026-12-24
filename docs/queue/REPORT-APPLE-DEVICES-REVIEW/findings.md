# REPORT-APPLE-DEVICES-REVIEW: findings on PR 828 (`claude/report-apple-devices` at `b8254a602`)

Blind: this session wrote none of the work. Read against REPORT-APPLE-DEVICES's brief and plan and §Reviews.

## Attack first: can a desktop with a touch screen now be `ios`? No.

`SYSTEMS` is tried in the order android, ios, windows, macos, linux, and the touch re-reading applies only when the
agent's family is `macos` (`named === "macos" && maxTouchPoints > 1`). Probed with `maxTouchPoints` 0 and 5 (*measured*,
node, this container): Chrome on Windows stays `chromium 131 windows`, Chrome on Linux, ChromeOS (`X11; CrOS`) and
Android Chrome's desktop mode (`X11; Linux x86_64`) stay `chromium 131 linux`, all not mobile. Only a browser sending a
Mac agent with touch points becomes `ios`: an iPad (intended), a Mac with a touch screen (none known; the page labels
this *theory*), or an agent spoofed by hand. The agents probed were built in the shapes the page quotes, not captured.

## The claims rerun

* `node --test client/viewer/telemetry.test.mjs`: 18 pass at `b8254a602`; on the parent's `telemetry.js`
  (`claude/readers-devices`), the two new tests fail and the 16 others pass.
* Mutants redone, each failing a new test: touch re-read on any system; threshold `> 9`; `OS` read before `Version`;
  `mobile` from the agent alone (`/Mobi|Android|iPhone/`); no iPad re-reading.
* A Mac agent without `Version/` (an iPad's other browser in desktop mode, a web view) gives major `null`, not 10:
  `/OS (\d+)_/` does not match `Mac OS X 10_15_7`. That is right: no number is better than a wrong one.
* Scratch merge onto `claude/release-v0` at `c5089e005`: no conflict; comment budget ok; every line doc within
  12 288 bytes (`docs/lines/native.md` 11 687); `check_links.py` 3 unresolved (the two in `docs/cloud-queue.md` and
  one more, as the row reported); all `client/viewer` tests 29 pass. The whole gate was not run: this container has no
  WASM pkg, as the row found. CI's gate runs only on `claude/release-*`, so no CI run exists for this commit.
* Nothing outside the brief changed: `telemetry.js`, its test, the evidence page, the line doc. The code is the
  brief's plan, two lines and the `mobile` flag; no simpler form found.

## Minors (wording only: gathered by the file's last row, no fix row)

* **m1, web views on iOS 26.** An app's web view (`WKWebView`'s default agent) sends no `Version/`, so its major
  comes from `OS`. Whether that token is frozen in a web view too is not stated in any source found (the WebKit bug,
  the Safari 26.0 notes and a 2025 device-detection article speak of Safari; Chrome on iOS, itself on WebKit, is not
  frozen). The page's "What stays wrong" names only "a browser on iOS 26 other than Safari"; under the native
  direction (the page inside an app) the web view is the case that matters, and should be named there with that
  *unknown*.
* **m2.** The code comment says "no Mac has a touch screen" as fact; the page labels it *theory*. One word ("assumed")
  or the pointer alone would keep the two in step.
* **m3.** Safari on visionOS is said to send the Mac agent (*theory*: not sourced here); if it reports touch points it is
  counted `ios`, phone or tablet. Worth one clause in "What stays wrong" if a source is found.

## Verdict

No blocker. Ready to merge: `claude/report-apple-devices`, `b8254a602` (stacked on PR 825, `claude/readers-devices`,
which merges first).
