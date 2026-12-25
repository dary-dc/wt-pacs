# OLD-WEBVIEW-SLIDER-REVIEW: findings (2026-12-25)

Blind review of OLD-WEBVIEW-SLIDER (`claude/app-features-by-route` at `dc105da10`, draft PR 838; commits `5e8e1f534`,
`f7de717c3`, `dc105da10`): the listing re-read, each line against the brief's plan. Not merged.

## What was re-read

* **The SDK repository's tags** (*measured*, 03:15 UTC): `addons_list-5.xml` names 16 `sys-img` sites; the row listed
  three (`android`, `google_apis`, `google_apis_playstore`), as the brief asked (`google_apis`, `default`). Within those
  three, every listed x86_64 API 33 to 35 package (the `-ext` and `ps16k` ones included) is in `versions.txt`, and nine
  revisions the row skips answer 404 (`previews.txt` header): the row's 57 hold.
* **Spot checks** (*measured*, the row's own `image-webview.sh`): `google_apis` `x86_64-34_r14` and `x86_64-35_r06` give the
  row's lines byte for byte (version and both APKs' sha256 prefixes).
* **Other phone-like tags** (*measured*, outside the brief's list): `google_atd`, `aosp_atd` 33 to 35, `google_apis_tablet` 34
  and 35, `aosp_tablet` 34, `google_playstore_tablet` 34, `android-desktop` 33 and 34: 101, 103, 113 or 124, none 120 to 123
  (`versions.txt`). Wear, TV, automotive and XR not read.

## B1 (blocker): images with WebView 120 and 122 exist and are served

The Android 15 preview images are no longer in any XML but still downloadable (`previews.txt`): `google_apis`
and `google_apis_playstore` `x86_64-VanillaIceCream_r01` to `_r05` (2024-02-16 to 2024-05-15). Their WebView
(*measured*, `image-webview.sh`, `versions.txt`):

| image | `ro.build.date` | WebView `versionName` |
| --- | --- | --- |
| `google_apis` `x86_64-VanillaIceCream_r01` | 2024-02-09 | 120.0.6099.193 |
| `google_apis` `x86_64-VanillaIceCream_r02` | 2024-02-20 | 120.0.6099.193 |
| `google_apis` `x86_64-VanillaIceCream_r03` | 2024-03-12 | 122.0.6225.0 |
| `google_apis` `x86_64-VanillaIceCream_r04` | 2024-04-10 | 124.0.6355.0 |
| `google_apis` and `_playstore` `x86_64-VanillaIceCream_r05` | 2024-05-13 | 124.0.6367.82 |

So `probe.md` §Item 13's verdict ("No image ships WebView 120 to 123 ... no emulator route is left"), its plain-words
paragraph, `features-by-route.md` C8's "no emulator image ships 120 to 123" and the line doc's entry are refuted, and
brief part (2) was skipped on a false premise. The row's own scope line (API 33 to 35 by level, listed tags) is true; the
claim drawn from it is not.

*Limits of this finding*: a preview OS, not a released Android; 122.0.6225.0 is a development build number, 120.0.6099.193 a
stable one (*theory*, Chromium's version scheme, not checked against a release list); read from the APK's manifest, not a
running page; nothing booted here.

## Minors

* m1: the listing's header says "API 33-35" by `api-level`; the preview codenames (`UpsideDownCake`, `VanillaIceCream`)
  were not tried by HEAD. Closed by B1's fix listing them.
* m2: `probe.md` §Item 13's limits name "x86_64 only, API 33 to 35"; they should also name the tags read.

## Fix rows

OLD-WEBVIEW-SLIDER-FIX and OLD-WEBVIEW-SLIDER-FIX-REVIEW, appended to `docs/queue-measure-2026-12-22.md`.

ready to merge: no (B1).

## For the owner, in plain words

The row said no phone emulator carries the old Android web engine (versions 120 to 123), so the slider's problem
there could only be checked on a real phone. That is wrong. Google's early test builds of Android 15 from February and
March 2024 can still be downloaded, and they carry versions 120 and 122. The fix row runs the slider check on one of them.
