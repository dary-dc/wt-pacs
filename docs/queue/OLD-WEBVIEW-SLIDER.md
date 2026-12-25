state: done
started: 2026-12-25 02:36 UTC
heartbeat: 2026-12-25 03:07 UTC
by: DH7Bq11h
outputs: claude/app-features-by-route, dc105da10, PR 838

## Resume

2026-12-25 03:06 UTC: section, line doc pushed (dc105da10); next: gate (scripts/gate.sh --quick --brief), line-doc size on a scratch merge into claude/app-options, result
2026-12-25 03:05 UTC: versions pushed (f7de717c3): 57 images, API 33 101-109, API 34 113, API 35 124, none 120-123; next: dated section in probe.md, line doc app.md, gate, result
2026-12-25 02:57 UTC: WebView read from 46 images: API 33 101-109, API 34 113 (all revisions), API 35 124; erofs (fsck.erofs) added for playstore 35; reading the ext/ps16k images (scratch todo3.txt); next: versions.txt into probe/old-webview/, result
2026-12-25 02:42 UTC: google_apis 34 r13 (build 2024-03-19) holds WebView 113.0.5672.136; reading every listed image's WebView (scratch one.sh: download, GPT+LP super parse, debugfs dump, aapt badging); next: versions table into probe/old-webview/, then protocol if a 120-123 image exists
2026-12-25 02:38 UTC: listing pushed (5e8e1f534, probe/old-webview/listing.txt); next: read WebView versionName from candidate images (API 34 google_apis r11-r13, playstore r11-r13, default r03-r04) by range-reading the zip
2026-12-25 02:36 UTC: claimed. Next: the brief.

## Result

No Android emulator image ships WebView 120 to 123 (*measured*). All 57 x86_64 system images the SDK repository still serves
for API 33 to 35 (`default`, `google_apis`, `google_apis_playstore`, the -ext and ps16k ones included) were downloaded and each
image's WebView APK was read from its `product` partition without booting (`aapt dump badging`). API 33 has 101 to 109, API 34
has 113 in every revision up to 2024-07, and API 35 has 124. Brief part (2) was not built. C8 (the slider) stays *theory* until
someone tries it on a device.
Fixtures and limits: only x86_64 images and only API 33 to 35. Only the image's own WebView was read, not one updated later
through the Play Store. The version comes from the APK's manifest, not from a page's user agent.
Outputs on `claude/app-features-by-route` (draft PR 838, into `claude/app-options`): `probe.md` has a new §Item 13 (listing, table,
verdict, plain words); the raw data is in `probe/old-webview/` (listing.txt, versions.txt); the tool is
`lab/devices/features-probe/image-webview.sh` with `super_partitions.py`; features-by-route.md's C8 line and the line doc were updated.
Gate: the full run stopped at its prerequisites (`wasm-pack` is not in this container). Comment budget and line-doc size passed.
The link and personal-path checks fail only in files this row did not touch. CI did not run on the PR.
Theory, not run: API 35's 124 is below 135, so a stock API 35 image could test C9 (the insets) but not C8.
For the owner: no emulator image has your oldest supported Android web engine (120 to 123). So the claim that the
slider lies flat there can only be checked on a real phone with such a version. Nothing in the product changes.
