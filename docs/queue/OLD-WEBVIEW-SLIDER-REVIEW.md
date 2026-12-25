state: done
started: 2026-12-25 03:09 UTC
heartbeat: 2026-12-25 03:21 UTC
by: R9BzB7ab
outputs: work ledger docs/queue/OLD-WEBVIEW-SLIDER-REVIEW/, claude/app-features-by-route ffb7195b7, PR 838 (not merged)

## Resume

2026-12-25 03:12 UTC: 03:30 UTC: found unlisted but served: google_apis(+playstore) x86_64-VanillaIceCream_r01-r05 (API 35 previews, 2024-02 to 05) and UpsideDownCake_r01-05; reading their WebView (scratch run2.sh) beside tablet/atd/desktop 33-35 (scratch run.sh, out.txt). Next: findings.md with the versions; a fix row if any is 120-123.
2026-12-25 03:10 UTC: 03:20 UTC: listing re-read from addons_list-5.xml: 16 sys-img tags; the row read 3; x86_64 API 33-35 also in google_atd, aosp_atd, google_apis_tablet, aosp_tablet, google_playstore_tablet, android-desktop, wear, tv, xr, automotive. Next: read WebView of the phone-like ones (tablet, atd, desktop 34) with the row's image-webview.sh, spot-check the row's 113/124 lines.
2026-12-25 03:09 UTC: claimed. Next: the brief.

## Result

Blind review of OLD-WEBVIEW-SLIDER (claude/app-features-by-route at dc105da10, draft PR 838). Not merged: one blocker.
Re-read (measured): the SDK's addons_list-5.xml names 16 system-image tags. The row read 3 of them, as its brief asked, and within those its 57 images hold. The skipped revisions answer 404. google_apis 34_r14 and 35_r06, re-run with the row's image-webview.sh, give its lines byte for byte. The ATD, tablet and desktop images for API 33 to 35 ship 101, 103, 113 or 124.
B1 (measured): the Android 15 preview images are in no XML but can still be downloaded. google_apis x86_64-VanillaIceCream_r01 and _r02 ship WebView 120.0.6099.193, and _r03 ships 122.0.6225.0. So §Item 13's "no image ships 120 to 123", C8's line and the line doc are refuted.
Fixtures and limits: a preview OS, not a released Android. Versions come from the APK manifest; nothing was booted. Wear, TV, automotive and XR images were not read.
Outputs: docs/queue/OLD-WEBVIEW-SLIDER-REVIEW/ (findings.md, versions.txt, previews.txt) on the ledger. The line doc is on claude/app-features-by-route at ffb7195b7; scratch-merged onto claude/app-options it is 6236 bytes, inside the limit. Fix rows OLD-WEBVIEW-SLIDER-FIX and -FIX-REVIEW are appended. Ready to merge: no.
For the owner: an emulator with the old web engine does exist after all, in Google's early Android 15 test builds. The fix row checks the slider on one of them.
