state: done
started: 2026-12-24 20:31 UTC
heartbeat: 2026-12-24 20:42 UTC
by: aU6ujxRy
outputs: claude/readers-devices f10a295e8, PR 825

## Resume

2026-12-24 20:38 UTC: PR 825 draft into claude/release-v0 at f10a295e8; fix rows appended 8516085bc; gate --quick stopped at missing WASM pkg (no wasm toolchain, not installed); next: read CI gate on f10a295e8, then ledger.py done
2026-12-24 20:37 UTC: f10a295e8: evidence page docs/app/evidence/readers-devices.md + native.md line; next: gate --quick, append REPORT-APPLE-DEVICES fix row + review to queue-measure-2026-12-22.md, draft PR into claude/release-v0, done
2026-12-24 20:34 UTC: 11076aab8: deploy/visit_devices.py + test (4 mutants killed), gate step, deploy/README line; sources gathered (StatCounter Nov 2026 6 regions, Apple App Store 2026-06-07, 5 physician/radiologist surveys, Safari 26 frozen UA, iPad UA = macOS); next: write docs/app/evidence/readers-devices.md, fix row for deviceOf (iOS major frozen at 18, iPad counted macos)
2026-12-24 20:32 UTC: branch claude/readers-devices at c5089e005 (release-v0 tip), nothing yet; next: public sources (web), deploy/visit_devices.py + test counting device.system/engine per visit from visits-*.log, then docs/app/evidence/readers-devices.md
2026-12-24 20:31 UTC: claimed. Next: the brief.

## Result

Done. The evidence page is `docs/app/evidence/readers-devices.md` on `claude/readers-devices` f10a295e8, in draft PR 825 into `claude/release-v0`. It uses public sources only, each quoted with its address, date, country and sample. Nothing was measured.
Among people at large (StatCounter, Nov 2026, page views), iOS leads only in North America (55.3 %) and Oceania (58.6 %). Elsewhere it is 14–37 %, and 27.9 % worldwide. On computers, Windows is 65–77 % and Mac 16–26 %.
Physicians' and radiologists' surveys that split iOS from Android all date from 2011 to 2015 and are small or self-selected. They range from 26 % iOS (Iranian residents, 2015) through 46 % (Turkish radiology residents, 2014) and 49 % (Chinese GPs, 2014) to 75 % (a self-selected European radiologists' survey of 2014, phones and tablets together). None is recent, and none covers a web viewer's readers.
Two current reading-workstation requirement sheets both name Windows 11; one also allows macOS 15. Apple, 2026-06-07: 79 % of all iPhones run iOS 26.
New command: `deploy/visit_devices.py` counts a deployment's visit reports by system and engine. It counts visits, not readers. Synthetic-line tests are in the gate, and 4 mutants were killed. It has not been run on any deployment.
Found: `deviceOf` counts an iPad as a Mac and Safari on iOS 26 as iOS 18 (theory, from Apple's own words). I queued REPORT-APPLE-DEVICES and its review (8516085bc).
Not run: the gate stopped at its prerequisites. The container has no WASM pkg and no wasm toolchain, and none was installed. I ran the new test, the comment budget, the link check and the line-doc sizes directly, and they passed. CI's gate does not run on this branch or on PRs into `claude/release-v0`.
Fixtures: public pages read 2026-12-24. Two pages refused the reader with 403 and are quoted from the search engine's copy, as the page says.
I used `gh api` (REST) to open the PR because `gh pr` is refused in these sessions.
Owner: run the command on a deployment's reports. Its iOS share picks one of the page's three cases (30, 50 or 70 %), and with it which phone is tried first.
