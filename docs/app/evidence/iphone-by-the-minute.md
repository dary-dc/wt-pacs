# One real iPhone without owning one: a let phone, a used one or a borrowed one

*Read 2026-12-25 by one session; nothing was opened, started or sent: no account, no trial, no form. **Sources and
theory only: nothing was run.** Each claim is labelled **source** (the service's own page, quoted, fetched 2026-12-25),
**derived** (arithmetic on those), **theory** (reasoned, not checked) or **not found** (the pages read do not say it;
not found is never counted as met). Most pages were read through a fetch tool that summarises a page and returns what
it reports as the page's words; the developer guides of AWS came back as raw text. Every quote below is to be opened
again before it is relied on (the review does that). Prices are a snapshot of that day. Corrected in place the same
day after a blind review (its findings on the work ledger): what the shell does
with a kill (§4), the verdict's not-found cells (§5), the return after 30 s (N13), and five smaller points; each
correction says so where it stands.*

**Decides:** whether the owner can have the iPhone cell of [`../decision.md`](../decision.md) §Owed 3 (the page kept in
a `WKWebView` on one real iPhone: peak memory and any kill at a study's fill, the one-thread decode time a frame against
Safari's on the same phone, the WebGL2 paint at steps and jumps, a return after 30 s away) without buying a phone.

**Outcomes and what each leads to.** (a) A let phone meets every need: the cell kit is built for that service and run
by the minute. (b) None does, but a borrowed or a used phone with a Mac does: the kit is built for a phone on a cable
and a Mac. (c) A let phone meets all but one need: it is the first sitting, and the unmet need waits for (b).

## 1. What the cell needs

| | need | why |
| --- | --- | --- |
| N1 | an iPhone on iOS 26 or 27 | the versions the page's needs were read against (`features-by-route.md`) |
| N2 | our own app installed: `lab/viewer-shell/ios`, a `WKWebView` on the `viewer://` scheme | the cell is the page *in the app*, not in Safari |
| N3 | a script drives the visits (`drive.js`'s steps), not only a hand | the visits are interleaved in a seeded order |
| N4 | the web content process's memory read back, its peak at a fill | the cell's first measure; iOS reports the app's limit, not that process's (*source*, `decision.md` §4) |
| N5 | a kill of that process seen, with its log | a kill counts and is never void |
| N6 | the page's own timings read back (decode per frame, paint stalls) | the decode time and the paint |
| N7 | the screen read back (video or screenshots) | the paint judged by read-back |
| N8 | Safari on the same phone | the control |
| N9 | the phone reaches a server of ours: TCP (the shell's WebSocket to the relay, `Shell.swift`'s `Carrier`); UDP only for the page's own WebTransport | the frames come from our server |
| N10 | a known phone state: reset between sessions, not shared during one | a warm or shared phone moves memory |
| N11 | about three hours on one phone | the cell's length as estimated when the question was set (*theory*) |
| N12 | what leaves us is only the app and public demo series, and is deleted after | the repository's rule: client data never leaves |
| N13 | the app sent to the background and brought back after 30 s, by script | a return after 30 s away is one of §Owed 3's measures (added 2026-12-25 after the review) |

## 2. Needs against each way

Met / partly / not met / not found, each with its source in §3. *TL* = Firebase Test Lab. N5 and N6 at a let phone
corrected 2026-12-25: the shell writes what it notes into a JSON file in the app's own Documents, not the device log (§4).

| need | AWS Device Farm | BrowserStack | Sauce Labs | TL | TestingBot, TestMu AI, Kobiton | borrowed or used iPhone + a Mac |
| --- | --- | --- | --- | --- | --- | --- |
| N1 iOS 26/27 | not found (fleet behind a login; its host runs "iOS 17 to 27") | met (App Live's list shows 26 and 27.2) | met for 26 (iPhone 17 series), 27 by its page | not found | not found | met from iPhone 11 / SE 2 |
| N2 own app | met, re-signed by the service | met, re-signed | met, re-signed (public phones must be) | met, re-signed | met (TestingBot re-signs) | met, free Personal Team |
| N3 scripted | met (XCTest UI, Appium) | met (App Automate) | met (XCUITest, Appium) | met (XCTest, Game Loop) | not read | met (Xcode, `xcodebuild test`) |
| N4 web content memory | **not found** | **not found** (its app performance covers iOS to 18 and 26 beta, the app's) | **not found** (Device Vitals: "the app's process"; Instruments only to iOS 16) | **not found** (metrics Android only) | not found | met by Instruments on the phone (*theory*, §4) |
| N5 a kill and its log | partly: the device console log comes back (*source*); the shell's kill line is in its own file, not that log (*read*), so only once the kit logs there | partly: device logs (off by default) and crash logs; the same | partly: logs among its artifacts; the same | not found | not found | met: jetsam reports on the device (*source*), the shell's file by Xcode (*theory*) |
| N6 the page's timings | partly: the app's own file coming back not found (the `.xcresult` bundle and `$DEVICEFARM_LOG_DIR` are the test host's, *source*); the device log, once the kit logs there | partly: the same (a result bundle, device logs) | partly: the same (logs, videos, screenshots) | met: Game Loop's results folder | not found | met (Web Inspector, the shell's file, the log) |
| N7 the screen | met (video, screenshots) | met (video) | met (video) | not met on iOS 18+ ("don't support videos") | not read | met (screen recording) |
| N8 Safari, same phone | partly: Safari web tests exist; the same phone not promised (public UDID changes) | partly: Safari is Live, a separate product | met on Live, "only Safari remains installed" | not found | not found | met |
| N9 our server | TCP met ("full, unhindered Wi-Fi"); UDP not found | partly: TCP through a VPN and proxy that "cannot be disabled"; UDP not found | TCP met; UDP not found | TCP met (known IP blocks); UDP not found | not found | met, the owner's own network |
| N10 known state | partly: the app removed; "data to persist ... in some cases" | met: factory settings after every use | partly: apps removed, no factory reset | met: data removed after every run | TestingBot: apps removed | met, the owner resets it |
| N11 three hours | met: two sessions (150 min cap) | met by plan; trial 30 + 100 min | met by plan; trial 60 min | not met: 45 min a test, 30 min a day on Blaze | trial minutes short | met |
| N12 what leaves | partly: the app 30 days, logs and video 400 days unless deleted; not encrypted at rest | partly: the app 30 days after last use, logs 30–60 days | partly: the app 60 days, artifacts 30 days | results 90 days; shut down 2027-09-30 | TestingBot: apps deleted | nothing leaves |
| N13 back after 30 s | not found; XCTest UI can (*theory*) | not found; XCUITest can (*theory*) | not found; XCUITest can (*theory*) | not found; XCTest can (*theory*) | not read | met (*theory*, the same XCTest) |

*Theory* for N13: XCTest sends the app away with `XCUIDevice.shared.press(.home)` and back with
`XCUIApplication.activate()`, so a service that runs XCTest UI tests probably can; no service's page was found saying it.

**No let phone meets N4** in the pages read: no service says it reads the memory of a `WKWebView`'s web content process
(`com.apple.WebKit.WebContent`), and the one that offers Instruments does so on private phones up to iOS 16. **No
service says anything about UDP** from its phones; that leaves the page's own WebTransport untried there, and the cell
as built needs only TCP (N9).

## 3. Sources, by service (fetched 2026-12-25)

**AWS Device Farm.** "$0.17 / DEVICE MINUTE"; "Device Farm comes with a one-time free trial of 1,000 device minutes.";
unmetered "STARTS AT $250.00/MONTH"; private "STARTS AT $200/MONTH." ([pricing](https://aws.amazon.com/device-farm/pricing/)).
"For the full list of devices, see the interactive device list in your AWS console"; "All devices have internet
connectivity. They do not have carrier connections" ([devices](https://docs.aws.amazon.com/devicefarm/latest/developerguide/devices.html)).
"macos_tahoe (Latest, recommended) | macOS Tahoe (version 26) | arm64 | iOS 17 to 27"
([test hosts](https://docs.aws.amazon.com/devicefarm/latest/developerguide/custom-test-environments-hosts.html)).
"Device Farm replaces the embedded provisioning profile with a wildcard profile and then re-signs the app."; "Re-signing
the app removes entitlements such as App Group, Associated Domains, ..."; "You need a Mac with Xcode installed."
([apps](https://docs.aws.amazon.com/devicefarm/latest/developerguide/apps.html)). "Device Farm supports XCTest UI tests
written in both Objective-C and Swift." ([XCTest UI](https://docs.aws.amazon.com/devicefarm/latest/developerguide/test-types-ios-xctest-ui.html)).
Remote access "includes both manual interaction in a web browser and running Appium tests from a local client";
"Device Farm stores your apps and files for 30 days and then deletes them from its system."
([sessions](https://docs.aws.amazon.com/devicefarm/latest/developerguide/sessions.html)). "Reports include complete
logcat captures for Android tests and complete Device Console logs for iOS tests."
([reports](https://docs.aws.amazon.com/devicefarm/latest/developerguide/reports.html)). "Video: A video capture of the
device screen during the session." ([session results](https://docs.aws.amazon.com/devicefarm/latest/developerguide/how-to-access-session-results.html)).
"each device has a full, unhindered Wi-Fi connection with internet connectivity"
([network](https://docs.aws.amazon.com/devicefarm/latest/developerguide/how-to-simulate-network-connections-and-conditions.html)).
"Your web applications will be tested in Chrome on Android and Safari on iOS." ([FAQ](https://aws.amazon.com/device-farm/faqs/)).
"Device Farm performs a series of cleanup tasks on each device in the public device fleet, including uninstallation of
your app."; "It is possible for data to persist between sessions in some cases, especially if you make use of the device
system outside the context of your app."; retention "Uploaded applications | 30", "Logs | 400", "Video recordings and
other artifacts | 400"; "Device Farm's physical mobile device testing data is not encrypted at rest."
([data protection](https://docs.aws.amazon.com/devicefarm/latest/developerguide/data-protection.html)). "There is a
150-minute hard limit to the duration of a remote access session." and "There is a 150-minute hard limit to the duration
of an automated test run" ([limits](https://docs.aws.amazon.com/devicefarm/latest/developerguide/limits.html));
for an XCTest UI run, "Device Farm collects your test output artifacts from $DEVICEFARM_DERIVED_DATA_PATH and reads the
bundle from there to build the report." ([XCTest UI](https://docs.aws.amazon.com/devicefarm/latest/developerguide/test-types-ios-xctest-ui.html));
`$DEVICEFARM_LOG_DIR` is "The path to the default directory where customer logs, artifacts, and other wanted files will
be stored for later retrieval", on the test host ([variables](https://docs.aws.amazon.com/devicefarm/latest/developerguide/custom-test-environment-variables.html));
these "will be available through the ListArtifacts API as your \"Customer Artifacts\""
([test spec](https://docs.aws.amazon.com/devicefarm/latest/developerguide/custom-test-environment-test-spec.html)).
A file in the app's own container coming back: not found (fetched 2026-12-25 for the fix). one region, `us-west-2`
([endpoints](https://docs.aws.amazon.com/general/latest/gr/devicefarm.html)). iPhone models, iOS memory, jetsam,
`os_signpost`, Instruments, UDP: not found.

**BrowserStack.** App Live's list shows iPhones on 26 and 27.2, e.g. "iPhone 18 Pro 27.2", "iPhone 17 26" (the bare
number read as iOS: *theory*) ([App Live devices](https://www.browserstack.com/list-of-browsers-and-platforms/app_live)).
"When you upload an iOS app for testing, BrowserStack automatically re-signs your main app and any secondary apps."
([re-sign](https://www.browserstack.com/docs/app-automate/appium/resign-ios-apps)); "You can choose Ad hoc deployment,
Enterprise deployment or Development deployment while exporting the IPA." ([FAQ](https://browserstack.com/support/faq/app-live/app-app-live/for-ios-what-export-method-should-i-choose-to-build-the-app-for-testing-on-browserstack-app-live)).
"Supported OS versions for App Performance V2 are Android 10-16 Beta and iOS 14–18 and 26 Beta."; "exclusive to Device
Cloud Pro, Device Cloud Pro + Visual Cloud, and Enterprise Pro plans" ([app performance](https://www.browserstack.com/docs/app-automate/xcuitest/debug-failed-tests/app-performance)).
"Crash logs are available for download only if your app crashes" ([crash logs](https://www.browserstack.com/docs/app-live/session-debugging/iOS-crash-logs)).
Devices use "custom VPNs on the remote devices to connect to the internet", "enabled on all BrowserStack devices and
cannot be disabled" ([FAQ](https://www.browserstack.com/support/faq/app-live/devices-and-operating-systems/why-do-browserstack-devices-have-vpn-or-proxy-enabled-and-can-it-be-disabled));
its tunnel is "a TCP-level connection" ([Local](https://www.browserstack.com/docs/app-live/local-testing/network-and-architecture)).
"After every use, we return the used device to its original factory settings." ([security](https://www.browserstack.com/security)).
"BrowserStack deletes an uploaded app after 30 days of inactivity." ([apps](https://www.browserstack.com/docs/app-automate/xcuitest/set-up-test-env/upload-apps/delete-apps)).
"The maximum duration for which the session execution is allowed on BrowserStack is 2 hours." ([timeouts](https://www.browserstack.com/docs/app-automate/xcuitest/timeouts)).
Free trial: "App Live: 30 minutes", "App Automate: 100 minutes" ([trial](https://www.browserstack.com/support/faq/plans-pricing/plans/what-do-i-get-with-a-free-trial)).
App Live's price: not in the page's text ([pricing](https://www.browserstack.com/pricing)). For XCUITest: "Get xcresult
bundle test reports for your XCUI test executions", with `enableResultBundle` "Default: false"
([reports](https://www.browserstack.com/docs/app-automate/xcuitest/view-test-reports)); "Device logs are system logs
specific to your application generated by iOS."; "Device logs are disabled by default."
([device logs](https://www.browserstack.com/docs/app-automate/xcuitest/debug-failed-tests/device-logs)). A file in the
app's own container coming back: not found (fetched 2026-12-25 for the fix).

**Sauce Labs.** "iOS 27 was available on real devices on release day." ([devices](https://saucelabs.com/platform/supported-browsers-devices));
iPhone 17 series on "iOS 26" ([changelog, 2025-09-19](https://changelog.saucelabs.com/en/now-available-iphone-17-series-on-sauce-labs-real-device-cloud-5qtvXSqi)).
"If you want to use our public devices, resigning must be enabled" ([re-signing](https://docs.saucelabs.com/mobile-apps/features/ios-app-resigning/)).
Device Vitals: "the amount of physical memory allocated to the app's process"; "first enable Instrumentation"
([vitals](https://docs.saucelabs.com/mobile-apps/features/mobile-app-diagnostics/device-vitals)). Instruments: "Enterprise
Plans only", "available on private devices only", "Xcode integration is only supported on iOS 16 and earlier."
([Xcode to remote devices](https://docs.saucelabs.com/mobile-apps/real-device-access-api/connect-adb-and-xcode-to-remote-devices/)).
"On iOS, only Safari remains installed."; "All apps installed by the customer are removed."
([cleaning](https://docs.saucelabs.com/mobile-apps/real-device-cleaning/)); "we do not perform factory resets"
([supported devices](https://docs.saucelabs.com/mobile-apps/supported-devices/)). "Sauce Connect 5 uses the HTTP/2
protocol to establish encrypted tunnels." ([Sauce Connect](https://docs.saucelabs.com/secure-connections/sauce-connect-5/)).
"Paid user sessions can run for up to 6 hours" ([live](https://docs.saucelabs.com/mobile-apps/live-testing/live-mobile-app-testing/)).
"$39" "per month, billed annually", "$49 month-to-month" for live on real devices (its included features are images,
not read) ([pricing](https://saucelabs.com/pricing)); trial "60 Automated and Live Testing minutes" ([signup](https://saucelabs.com/signup)).
Apps "are retained for up to 60 days" ([storage](https://docs.saucelabs.com/mobile-apps/app-storage/)); "videos,
screenshots, and logs, are retained for 30 days" ([archive](https://docs.saucelabs.com/test-results/archived-test-results)).
`saucectl`'s `artifacts`: "how to manage test output, such as logs, videos, and screenshots"
([XCUITest](https://docs.saucelabs.com/mobile-apps/automated-testing/espresso-xcuitest/xcuitest/)). A file in the app's
own container coming back: not found (fetched 2026-12-25 for the fix).

**Firebase Test Lab.** "Firebase Test Lab is deprecated and will be fully shut down on September 30, 2027."
([migrate](https://firebase.google.com/docs/test-lab/migrate)). "Test Lab re-signs your app with its own provisioning
profile and certificate." ([XCTest](https://firebase.google.com/docs/test-lab/ios/run-xctest)). "all test types can run
up to a maximum of 45 minutes on physical devices"; "remove app data and reset system settings for physical devices after
every test run" ([get started](https://firebase.google.com/docs/test-lab/ios/get-started)). "iOS 18+ devices don't
support videos in the results." ([devices](https://firebase.google.com/docs/test-lab/ios/available-testing-devices)).
"$5 per hour for each physical device"; Blaze "30 minutes of test time per day on physical devices"
([pricing](https://firebase.google.com/docs/test-lab/usage-quotas-pricing)). iOS 26/27, iOS memory, Safari, UDP: not found.

**Others with real iPhones.** TestingBot: "we will automatically re-sign the .ipa file with our own provisioning
profile" ([re-signing](https://testingbot.com/support/app-automate/help/app-resigning)); "All apps that have been
installed by the customer are deleted." ([cleaning](https://testingbot.com/support/mobile/cleaning)); from $20 a month
billed yearly ([pricing](https://testingbot.com/pricing)). TestMu AI (formerly LambdaTest): Real Device Plus Live
"$49/month", the month-to-month price; its FAQ: "Real Device Plus Live ($39/month) … billed annually" (the review's
reading, 2026-12-25) ([pricing](https://www.testmuai.com/pricing/)); its own blog: "TestMu AI's docs don't in any way describe the
process of attaching Instruments to Real Device Cloud iPhones." ([blog](https://www.testmuai.com/blog/xcode-instruments/)).
Kobiton: "Starting at $83/month", "500 mins / month" ([pricing](https://kobiton.com/pricing/)). HeadSpin's and
Perfecto's own prices: not found (a 403 on Perfecto's). Memory of the web process at any of them: not found.

**Apple, for a borrowed or used phone.** A free Personal Team: "You can register up to 3 devices, which expire after 7
days."; "Provisioning profiles that enable apps to be installed on a device will expire 7 days from issuance."
([memberships](https://developer.apple.com/support/compare-memberships/)); the paid programme "$99 annual membership"
([programs](https://developer.apple.com/programs/)). "Turn on Developer Mode on a device to run your app on the device
through Xcode." ([Developer Mode](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device)).
"Jetsam event reports describe the system-memory conditions under which the operating system terminated an app."; "The
Crashes organizer doesn't include jetsam event reports, so retrieve them directly from a device."
([device logs](https://developer.apple.com/documentation/xcode/diagnosing-issues-using-crash-reports-and-device-logs));
"Only the jettisoned process has the reason key." ([jetsam reports](https://developer.apple.com/documentation/xcode/identifying-high-memory-use-with-jetsam-event-reports)).
`isInspectable`: "A Boolean value that indicates whether you can inspect the view with Safari Web Inspector." "Defaults
to false." ([WKWebView](https://developer.apple.com/documentation/webkit/wkwebview/isinspectable)). "After adding
signposts to your app using OSSignposter, you use Xcode's Instruments app to record your app's behavior"
([signposts](https://developer.apple.com/documentation/os/recording-performance-data)). iOS 26 and 27 run from iPhone 11
and iPhone SE (2nd generation) ([models](https://support.apple.com/guide/iphone/supported-models-iphe3fa5df43/ios)).
A developer's report, not Apple's: "com.apple.WebKit.WebContent process is being killed by the kernel's memorystatus
jetsam mechanism when it exceeds the ActiveHard 2048 MB limit" on an iPhone 17 Pro, iOS 26.3–26.4.1
([forum 823061](https://developer.apple.com/forums/thread/823061)). Used, a snapshot: "In December2026, iPhone 11 prices
starts at $170.00" (the review's fetch; $173.00 at this page's first) ([resale](https://www.backmarket.com/en-us/c/iphone/iphone-11-price)); Apple's cheapest refurbished
iPhone "$659.00" ([refurbished](https://www.apple.com/shop/refurbished/iphone)).

## 4. What theory adds

* **N4 on a phone of one's own.** Instruments on a phone on a cable can record every process, the web content process
  among them, and the jetsam report names the process killed with its pages (*theory* for the first, *source* for the
  second). No let phone was found to offer either for iOS 26/27; an app cannot read another process's memory, so the
  shell cannot report it itself (*theory*).
* **N5 and N6 at a let phone** (corrected 2026-12-25; it said the shell had no such method). `Shell.swift:213` has
  `webViewWebContentProcessDidTerminate`, which `note`s "content process terminated" into the shell's events; those and
  the page's report reach a JSON file in the app's Documents (`write`, `Shell.swift:32`), not the device log (*read*).
  AWS, BrowserStack and Sauce Labs return the device log, video and the test runner's `.xcresult` or logs (*source*);
  none was found returning a file of the app's own container. A UI test runs in its own process and cannot read the
  app's container (*theory*). So **the cell kit owes a need**: the shell logs each event and the page's report to the
  device log as well as its file. The cell kit's row already owes a killed web process reaching its verdict; this need
  goes to it, not to a fix row here.
* **One model is one memory limit.** iPhones' limits differ with their memory (Apple's reply in the forum thread above:
  "iPhones do indeed have stricter jetsam limits than iPads"); an iPhone 11 (4 GB) answers for the smallest phone on
  iOS 26, not for the most common (*theory*; which iPhone readers hold most is an open question, not read here).
* **Which Mac** (added 2026-12-25, the review's reading of Apple's
  [requirements](https://developer.apple.com/xcode/system-requirements/)): Xcode 27.3 needs "macOS Tahoe 26.6 or later",
  Xcode 26 runs on "macOS Sequoia 15.6 - macOS Tahoe 26.x"; a phone on iOS 27 needs Xcode 27's SDK to build for it
  (*theory* that 26 cannot), so an older Mac caps the cell at iOS 26.
* **A Mac is needed in every way.** Device Farm says it outright; a device build for any service is made by Xcode; a
  phone of one's own is run from Xcode. A GitHub macOS runner builds the app but holds no phone, and a signing identity
  there would be a secret, which the queue's rules forbid (*theory*).

## 5. Verdict

**Outcome (b).** *Scope: services' public pages of 2026-12-25 only; nothing tried.* Corrected 2026-12-25: it read "(b),
with (c) as a free first half" and said AWS "meets all but N4", counting its not-found N1 as met; no let phone is at (c).

* *Corrected 2026-12-25:* a borrowed iPhone or Mac is not a way open to us (the owner), so this way is closed and the
  cheapest left is a used iPhone 11 (below) or a let service's partial answer. As first written:
  **The cheapest way that meets every need: a borrowed iPhone on iOS 26 or 27 (iPhone 11 or newer) and a Mac with
  Xcode, signed by a free Personal Team: $0** (*source* for the team's limits; *theory* for N4 by Instruments and for
  N13). A used iPhone 11 if none is lent: about **$170** (*source*, a resale snapshot), one model's limit only. The Mac
  must run Xcode 27 for a phone on iOS 27 (§4).
* **The let services, cell for cell with §2** (N9 counts the TCP the cell needs; UDP not found at any):

  | service | met | partly | not met | not found |
  | --- | --- | --- | --- | --- |
  | AWS Device Farm | N2, N3, N7, N9, N11 | N5, N6, N8, N10, N12 | — | N1, N4, N13 |
  | BrowserStack | N1, N2, N3, N7, N10, N11 | N5, N6, N8, N9, N12 | — | N4, N13 |
  | Sauce Labs | N1, N2, N3, N7, N8, N9, N11 | N5, N6, N10, N12 | — | N4, N13 |

  N5 and N6 turn met only once the cell kit logs to the device log (§4); N13 is *theory* at all three; N4 is met by none.
* **The cheapest let way: AWS Device Farm's one-time trial of 1,000 device minutes, $0 for the three hours**, $30.60
  after it (*derived*: 180 × $0.17), in two runs under its 150-minute caps. **The one look that settles its N1:** the
  console's device list, by the owner, once the account exists: an iPhone on iOS 26 or 27 there, or not. BrowserStack
  and Sauce Labs meet N1 on their pages but their trials (30 + 100 and 60 minutes) are short of three hours. What
  leaves: the app and the demo series' frames through our server; AWS keeps the app 30 days and logs and video 400
  days unless deleted.
* **What the owner would do by hand**, the borrowed way: (1) install Xcode on a Mac and sign in with an Apple Account
  (a Personal Team appears); (2) on the iPhone, Settings › Privacy & Security › Developer Mode on, restart; (3) cable it,
  trust the Mac; (4) run the cell kit's command, which builds `lab/viewer-shell/ios` for the phone and runs the visits;
  (5) Instruments records the web content process across a fill; (6) after the visits, Device Hub's Reports tab copies
  any jetsam report; (7) Safari on the same phone opens the same page as the control. The exact commands are the cell
  kit's page, owed next. The let way: create an AWS account, look at the console's device list (N1), upload the
  device `.ipa` and the XCTest UI runner, run, download the logs and video, and delete the upload after. Both are the
  cell kit's to make (corrected 2026-12-25): today `lab/viewer-shell/ios/run.sh` builds for the simulator only and
  there is no XCTest runner.

## 6. What the cheapest way cannot answer of §Owed 3

From the blind review (2026-12-25), *theory* unless marked:

1. **A true peak of the web content process.** Instruments' process-wide memory view samples, so a peak between samples
   is missed: "peak at a fill" is a sampled maximum with its interval stated. Allocations and VM Tracker cannot attach
   to `com.apple.WebKit.WebContent`, a system process. A jetsam report gives that process's pages only when it is killed
   (*source*: "Only the jettisoned process has the reason key").
2. **Any other phone.** One phone is one memory limit and one chip. The forum report (*source*, a developer, iPhone 17 Pro)
   puts the web process's kill at "ActiveHard 2048 MB", so the limit is not a fraction of the RAM to scale from: an
   iPhone 11's result says nothing of the iPhones readers hold most (not known).
3. **Safari's control, scripted.** By hand it is met; driven by script in the same seeded order is not read here
   (Safari's remote automation with `safaridriver` is the likely way, unread). By hand, the arms are not interleaved.
4. **iOS 27 without a new enough Mac** (§4): an older Mac caps the phone at iOS 26.
5. **Its times as more than one sitting's.** One borrowed phone, battery and heat unknown, one afternoon: the decode
   time and paint against Safari stand as a comparison on that phone, not as a figure for iPhones.

It does answer the kill with its report, the paint by read-back, the return after 30 s and the network (the owner's
own, UDP included).

## Fixtures and limits

Pages read, not tried; device lists behind logins (AWS) or drawn by script (Sauce Labs) were not seen, so a "met" for
iOS 26/27 rests on a list page or a release note. Quotes came through a summarising fetch except AWS's developer guide;
the review opens each again. A price is the day's. UDP from every service: not found, not tested.

## For the owner, in plain words

You can get the iPhone answer without buying a phone, if someone lends you an iPhone 11 or newer on iOS 26 or 27 for
an afternoon and you have a Mac new enough for the newest Xcode: Apple's free signing is enough, and only a phone on
your own cable lets us read how much memory the page uses inside the app, the first thing the question needs. Even
then it is one phone's answer, and the memory is sampled, not a true peak. None of the rental services says it can
show that number, and none says it hands back the files our test app writes, so the test app will also write to the
phone's log, which they do return. Amazon's Device Farm gives 1,000 free minutes once, enough for three hours, but its
list of iPhones is behind a login: you would look at it first, once the account exists. A used iPhone 11 costs about
$170. Nothing has been opened or tried; each of these steps is yours.
