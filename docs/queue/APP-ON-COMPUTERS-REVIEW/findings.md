# APP-ON-COMPUTERS-REVIEW: findings

*Blind review, 2026-12-24, of PR 831, `claude/app-on-computers` `65330a87b`: `docs/app/evidence/app-on-computers.md` and
its two pointer lines in `docs/app/README.md` (goal, Open 7) and `docs/lines/app.md`. The reviewer wrote none of it.
Nothing was built or run. The fifteen official pages were fetched again 2026-12-24 21:30 UTC, reduced to text (sha256 of
the text, first 12: S1 `8e3265ab326d`, S2 `41377a373cbe`, S3 `d3102323626b`, S4 `85cb16116aa3`, S5 `bd91c59d947b`, S6
`eb14ab002d8f`, S7 `d373bc261332`, S8 `f504d13d099c`, S9 `a0829e730c48`, S10 `9e5235b597a6`, S11 `fd8a76a6773d`, S12
`a70eb62a7488`, S13 `960ec26ffef7`, S14 `fd16d0524f20`, S15 `ffdda0cccf22`; the two Apple pages read from their
documentation JSON).*

**Verdict: no blocker; not merged (the brief).** Four minors and two notes below, all wording or scope; by this file's
rules they wait for the gathering row, no fix row for them alone. The recommendation (computers wait for the phones;
Electron keeps the measured engine; Tauri if the phone's part is Rust) stands on what was checked.

## What holds

* **Every quotation is verbatim.** All 36 quoted strings of S1–S15 were found exactly on today's pages, and each in the
  sense the page gives it: S10's sizes are its table's "0MB", "~1.8MB", "~127MB", "~180MB"; S12's "over 250 MB" is the
  Fixed Version's binaries (S10's ~180 MB is the installer's growth, the two not in conflict); S13 counts "loopback" in
  a "local network request" and gives the prompt "launching in Chrome 142" and an enterprise policy "will also be
  adding"; S14 gives Intel Macs through Mac Catalyst only; S9's "You must update the app" is the line-of-business row.
* **The measured claims trace** at `65330a87b` with their scope: engines.md rows 1–12, note 5 (WebKitGTK 2.52.6, no
  `SharedArrayBuffer`, measured twice); client/design.md §Open "Safari holds the view worker" (about 15 s, two runner
  images, virtual GPUs) and safari-draws-the-release.md's 13.1–16.9 s behind the plain words' "13 to 17 seconds";
  ios-shell.md i1 (`crossOriginIsolated` false on the app's scheme, simulator); README Open 1's 1.6–2.7 s, said to be a
  stand-in; routes-compared.md's 5.4–25.9 ×; decision.md §4's 1.01–1.05 × (on `claude/native-transport-decision`,
  unreviewed, said so); readers-devices.md §Computers' 65.21–76.59 % Windows, 16.1–26.0 % macOS, 4.85–6.12 % Linux and
  the two Windows 11 sheets.
* **The brief's frame is there**: half a page in plain words at the top; seven ways, each with how it works, the engine,
  the network part and its language, pros, cons, what refutes it; the three systems in §3's table; network change on a
  computer (§1, labelled theory, no count); when it must be decided (§4). Labels used throughout.
* **Nothing outside the brief changed**: three files, documents only. Merged onto `claude/app-options` in a scratch tree:
  every line doc within 12 288 bytes (`docs/lines/app.md` 3 340); `scripts/check_links.py` 3 unresolved, the base's own
  three, none in this change. No private product, vendor, person or host named.

## Minors

* **m1. Electron on managed Windows leaves out what S5 says.** §2.1 "Squirrel's per-user install on Windows (S5)": S5
  does not say per-user. It does say "If your app is running as an MSIX package (created with electron-windows-msix and
  detected via process.windowsStore), the module uses the MSIX updater", and `.msix` is a kind S9's device manager
  deploys. So Electron has an installer of the device manager's own kind with an updater; §2.1 and §3's "installer we
  build" should say so. It narrows a con of Electron's; it does not move the recommendation.
* **m2. Three ways miss part of the frame.** The brief asks each way's memory, size and update, and its signing and
  installing on managed computers: §2.3 (the system web view held directly) has neither but the Fixed Version's size;
  §2.4 (a browser with a local program) has no signing or install path for the program; §2.5 (the phone's app on a Mac)
  has no install path on a managed Mac beside §3's "Mac App Store", unsourced (S14 says nothing of the store). A clause
  each, or "as Tauri's" where it is.
* **m3. A few platform claims unquoted.** The brief asks every platform claim quoted from its official page: §2.3's
  "WebView2 on Windows from C++ or .NET, WKWebView on macOS from Swift" and §3's "Mac App Store" have no source; §2.5's
  "Its web view is WKWebView" is labelled *theory*, which is honest but a quote exists to be had. Label or source each.
* **m4. Two attributions slightly off.** §1 "Windows: 'Both Windows and macOS prevent…'" puts a two-system quote under
  "Windows:"; §1 "Chromium has every row measured (engines.md §So)": §So says "every row is measured or runnable here",
  and rows 11 and 12 are partly sourced, not measured.

## Notes

* **n1. Linux's shared memory is the port's, not one build's.** §2.2 rests "Linux out as shipped" on one WebKitGTK
  2.52.6 build. WebKit's own tracker carries it for the GLib ports: bug 269208, "[GLib] Enable SharedArrayBuffer?",
  status NEW, reported 2024-02-12: "Why is that disabled by default? Workaround is to set this env var:
  JSC_useSharedArrayBuffer=true"; comment 5 (2026-01-06): "I think the plan is to reenable SharedArrayBuffer after
  SiteIsolation is ready and enabled" (<https://bugs.webkit.org/show_bug.cgi?id=269208>, fetched 2026-12-24). That
  strengthens the claim, and names a lever the page does not: an app that owns its process can set the variable before
  WebKit starts (*theory*: not tried; whether it is wise, given why the port keeps it off, is the question). Worth one
  clause in §2.2 when the page is next touched.
* **n2. The browser kept's Mac con is Safari's only.** §2.7 gives "Safari's paint hold on a Mac as in every Mac way but
  Electron" as a cost of keeping the browser; a Mac reader in Chrome has none. The table and §2.7 could say "in Safari".

## For the owner, in plain words

The page on how computers would be served is sound. I checked every sentence it quotes from Electron, Tauri, Apple,
Microsoft and Chrome against those pages today, and each is there, word for word, meaning what the page says it means.
Every number it borrows from our own tests is where it says, with the same limits (test machines, not readers'). Its
advice stands: decide computers after the phones, because a computer barely changes network and so needs none of the
phone's native part; Electron is the safe pick for keeping the exact browser engine we tested; Tauri is the small pick
if the phone's network part ends up in Rust, at the price of Safari's paint problem on Macs and a Linux gap that WebKit's
own developers confirm is still open. The small gaps are wording: Electron can in fact ship as an MSIX package that
hospital device managers install and update, which the page should say; three of the seven ways skip their install and
update story. None of this needs a separate fix now; it waits for the round that gathers such small corrections.
