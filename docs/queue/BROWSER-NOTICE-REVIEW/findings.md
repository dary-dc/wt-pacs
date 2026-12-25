# BROWSER-NOTICE-REVIEW: PR 887, `claude/browser-notice` 334b563c9 into `claude/release-v0`

Blind: this session wrote none of the work. Read 2026-12-25 by the reviewing session, against the brief
(`docs/queue-measure-2026-12-22.md` §BROWSER-NOTICE) and §Reviews.

## What was checked

* **Diff**: 10 files, client only (`screen.js` notice, `telemetry.js` `browserOf` extracted from `deviceOf`, both pages'
  CSS and calls, tests, `client/README.md`, `docs/lines/client.md`). Nothing outside the brief but m2 below.
  `claude/release-v0`'s tip 851d5130c is already in the branch (the scratch merge is a no-op).
* **One engine definition, shared**: `noticeOf` calls `browserOf`, which `deviceOf` now calls too; `ENGINES` stays defined once.
* **Claims rerun** (measured, this container, Node): `screen.test.mjs` ok; `telemetry.test.mjs` 16 pass 0 fail; the
  six user agents the brief names (Chrome, Edge, Samsung Internet: none; Firefox, Safari: "Made for Chrome, Edge…";
  Chrome on iOS and an iPad asking for a computer's pages: "this device's browsers are not fully supported yet", no
  "Chrome", "Edge" or "install"). Every other viewer unit test the gate runs: ok.
* **Mutants redone** (`mutants.py` here, written by this session, not the author's `mut.sh`): 12, all killed — engine
  test, iOS branch, iPad touch rule, the closed key read, the closed key write dropped, its `try` dropped, a throwing
  store read as closed, `hidden` not set, `aria-label` dropped, the iPad's `Version/` major, `mobile` for iOS, `prepend`.
* **Screenshots** (`docs/queue/BROWSER-NOTICE/`, read): Chromium told it is Firefox or Chrome on iOS, 390×844 and
  1280×800. On the viewer the picture and the slider start below the notice; the close button is 44 px on a phone;
  nothing covered on either page. Stand-in: Chromium with another user agent, not Firefox or Safari themselves.
* **Nothing before the first picture**: `noticeOn` is synchronous, placed before the metadata wait; the view is made
  after `watchRoom` takes `--notice` (read, not timed).
* **Gate**: the whole gate stops here at prerequisites (no `client/transport/wasm/pkg`; building it fetches tools, which
  a worker does not install). Run by hand on 334b563c9: comment budget ok; line docs within size; the 12 viewer unit
  tests ok; `tsc -p tsconfig.check.json` ok; `check_links.py` 3 unresolved, the same 3 on `claude/release-v0` 851d5130c
  (not this change). Log: `gate.log`, `parts.log`. CI did not run on 334b563c9 (no check run on the commit).
* **Simpler form looked for**: none found. One `<p>` built in JS for both pages, one storage key, one CSS variable
  joined to `--top`; a static element in both HTML files would add a second copy of the words.

## Findings (no blocker)

* **m1** — In an iOS app's web view the user agent names the iPhone, so the notice shows inside the app too ("this
  device's browsers are not fully supported yet"), wrong in an app. Theory, from the code; not run. For the app
  routes' work, not this PR: the app sets the closed key or the page learns it runs in the app.
* **m2** — `deviceOf` now reports an iPad asking for a computer's pages as `ios`, `mobile: true` (was `macos`, false).
  Right, and it follows from the one definition, but visit reports from such iPads before and after differ. Noted only.
* **m3** — Lab tools that open the viewer in Playwright's Firefox or WebKit now get the notice, and the picture loses
  its height. Theory, from the code; no such run checked. A lab run there sets `localStorage["wt-pacs.notice"]="1"`.
* **m4** — The viewer's room for the notice (`makeRoom("--notice")`, the `--top` sum) has no automated test; it is
  shown only by the screenshots.

ready to merge: claude/browser-notice, 334b563c9

## For the owner, in plain words

The notice does what you asked. On Firefox and Safari on a computer it says the viewer is made for Chrome, Edge and
other Chromium browsers; on an iPhone or iPad it says only that these devices' browsers are not fully supported yet and
does not tell anyone to install Chrome. Chrome, Edge and Samsung Internet see nothing. The × hides it for good in that
browser. On a phone it pushes the picture down rather than covering it. I broke the code twelve ways and the tests
caught each. Two things to know later: inside an iPhone app built around our page the notice would show too, and the
lab's Firefox and Safari runs will see it unless they close it first. Nothing blocks merging.
