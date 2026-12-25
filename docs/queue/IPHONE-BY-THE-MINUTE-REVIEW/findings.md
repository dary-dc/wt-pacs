# IPHONE-BY-THE-MINUTE-REVIEW: findings

Blind review, 2026-12-25, of `docs/app/evidence/iphone-by-the-minute.md` on `claude/iphone-by-the-minute` at `44fec3bc3`
(draft PR 881 into `claude/channels-joined`), against its brief and its status file's Plan. The reviewer wrote none of it.

## How the sources were reopened

Every page behind a met or a price was fetched again on 2026-12-25 14:10–14:30 UTC with `curl` (raw HTML, tags stripped,
entities and quotes normalised) and each quoted phrase was searched for: `check.py` reads `quotes-in.tsv` (79 phrases, 54 pages; a phrase is a quote's key words,
not always the whole quote) and writes `quotes.tsv` (found in the text / found only in the raw HTML / missed, with the HTTP code). Pages
`curl` could not read were reopened otherwise: Apple's documentation through its own JSON (`/tutorials/data/documentation/…json`),
Kobiton's page and Apple's forum thread through a summarising fetch (Cloudflare and a security check refuse `curl`).

**Result (measured):** 79 of 79 quoted phrases are on their pages today. 69 found in the page text by `curl`, 2 in the raw
HTML only (Back Market's price and `isInspectable`, script-drawn), 5 Apple documentation quotes in Apple's JSON, Kobiton's
"Starting at $83/month" and "500 mins / month" and the forum's "ActiveHard 2048 MB limit" (iPhone 17 Pro, iOS 26.3–26.4.1)
and "iPhones do indeed have stricter jetsam limits than iPads" (an Apple Frameworks Engineer) through the summarising
fetch. No quote is false. Two prices need a word (M1, M2). *Limits:* one fetch per page, one day; a page's script-drawn parts
were read only as raw HTML; the two summarised fetches are as good as that tool.

## Blockers

**B1. A read claim is false.** §4 says "today's `Shell.swift` has no such delegate method (*read*)" and the Result builds
"No fix row" on it. `lab/viewer-shell/ios/Shell.swift:213` at `44fec3bc3` has
`func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { note("content process terminated") }` (in the base
branch already, since `7d0265a6f`). What it does matters to N5 and N6 at a let phone: `note` appends to the shell's
in-memory `native.events`, which reaches a JSON file in the app's Documents (`write("return", …)`), not the device log.
So "that line reaches a device log every service returns" (*theory* on the page) does not hold for the code as it is, and N6's
"the app writes them to the device log" is not what the app does: its rows are files in its container. Whether each
service hands back the app's files (an XCTest attachment, AWS's custom artifacts) is not read on the page. Fix: say what the
shell does, and either read for each kept service how an app's files come back or state that the kit must log to the
device log, as a need the cell kit owes.

**B2. The verdict counts not-found as met.** The page's rule: "not found is never counted as met". The verdict says AWS
Device Farm "meets all but N4", but its own table has AWS at N1 **not found** (the fleet is behind a login; "iOS 17 to 27"
is the test *host*'s range, not the phones'), N5 and N8 **partly**, N9's UDP **not found**. Fix: the verdict says which
needs AWS meets, which it may meet and which it does not, and names the one look that settles N1 (the console's device
list, by the owner, after the account exists); same for BrowserStack and Sauce Labs, which meet N1 on their pages.

**B3. A need of §Owed 3 has no row.** `decision.md` §Owed 3 and the page's own *Decides* include "a return after 30 s away";
N1–N12 hold no need for sending the app to the background and back, and no service is read for it. *Theory:* XCTest can do
it (`XCUIDevice.shared.press(.home)`, then `XCUIApplication.activate()`), so any service that runs XCTest UI probably can;
the page should say so, labelled, with the service's own words if any page states it.

## Minors (no fix row of their own; folded into the fix since one exists)

* **M1.** Back Market today: "In December2026, iPhone 11 prices starts at $170.00" (was $173 at the row's fetch). A snapshot; say
  "about $170".
* **M2.** TestMu AI's "$49/month" is the month-to-month card; its own FAQ gives "Real Device Plus Live ($39/month) … billed
  annually". Name the basis, as Sauce Labs' is named.
* **M3.** "A Mac" is understated for the owner's choice: Apple's Xcode requirements page gives Xcode 27.3 "macOS Tahoe 26.6
  or later" and Xcode 26 "macOS Sequoia 15.6 - macOS Tahoe 26.x"; a phone on iOS 27 needs the Xcode 27 SDK to build for it
  (*theory* that 26 cannot) ([requirements](https://developer.apple.com/xcode/system-requirements/)).
* **M4.** AWS's limits page gives the same "150-minute hard limit to the duration of an automated test run", the one the
  XCTest way meets; the page cites only the remote-access one.
* **M5.** The let way's steps ("upload the `.ipa` and the XCTest runner built on the Mac") name things that do not exist:
  `lab/viewer-shell/ios/run.sh` builds for the simulator only (`iphonesimulator`, `codesign --sign -`), and there is no XCTest
  runner. Say they are the cell kit's.

## What the cheapest way cannot answer of `decision.md` §Owed 3

The cheapest way is a borrowed iPhone 11 or newer and a Mac with Xcode. Against §Owed 3 (*theory* unless marked):

1. **A true peak of the web content process.** Instruments' process-wide memory view samples; a peak between samples is
   missed, so "peak at a fill" is a sampled maximum with its interval stated. Allocations and VM Tracker cannot attach to
   `com.apple.WebKit.WebContent`, a system process the developer may not debug. A jetsam report gives that process's pages only
   when it is killed (*source*: "Only the jettisoned process has the reason key").
2. **Any other phone.** One phone is one memory limit and one chip. The forum report (*source*, a developer, iPhone 17 Pro, 12 GB)
   puts the web process's kill at "ActiveHard 2048 MB" on a phone with far more memory, so the limit is not a fraction of the
   RAM one can scale from: an iPhone 11's result says nothing of the iPhone readers hold most (not known: READERS-DEVICES).
3. **Safari's control, scripted.** Safari on the same phone is met by hand; driven by script with the same seeded order is
   not on the page (Safari's Remote Automation with `safaridriver` is the likely way, unread). By hand, the arms are not
   interleaved as the rules ask.
4. **iOS 27, without a new enough Mac** (M3): an older Mac caps the phone at iOS 26.
5. **Its times as more than one sitting's.** One borrowed phone, battery and heat unknown, one afternoon: the decode time
   and paint against Safari stand as a comparison on that phone, not as a figure for iPhones.

The kill (with its report), the paint by read-back, the return after 30 s and the network (the owner's own, UDP included)
it does answer.

## Verdict

Not ready to merge. The sources hold; B1 (a false read of the shell, on which "no fix row" rests), B2 (the verdict breaks the
page's own not-found rule) and B3 (a need of §Owed 3 missing) append **IPHONE-BY-THE-MINUTE-FIX** and its review.
