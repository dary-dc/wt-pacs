# IPHONE-WAYS-COMPLETE-FIX-REVIEW: findings

Blind review (this session wrote none of §9, its review or its fix) of `claude/app-options` at `9cecefb48` (PR 707,
draft, into `claude/app-frameworks`) against `8919bf6e0`, by IPHONE-WAYS-COMPLETE-FIX's brief and
`docs/queue/IPHONE-WAYS-COMPLETE-REVIEW/findings.md`. Read 2026-12-23 17:08–17:25 UTC. Docs only; nothing was run.

## What changed, and where

`git diff 8919bf6e0 9cecefb48`: two files. `docs/app/evidence/ways-into-an-app.md`: the answer (the iPhone bullet,
the Latin-1 bullet), §2.2's one row (m1), §9.1–§9.2 and §9.4–§9.5, sources O129–O134, one paragraph added to the plain
words. `docs/lines/app.md`: the "every way" entry and one owed item. Nothing else in the file or the branch moved.

## The blockers

* **B1 closed.** Every row of §9.1 (a) 37, (b) 15, (c) 5 and §9.2's 14 has the new column. Checked by script: each
  cell is non-empty and names copies, threads, worker, memory, away and App Store, or points to a row or to a shared
  default (**mem =**, **away =**, **wk =**, **AS =** stated once above table (a), each sourced or labelled). The cells
  left at "—" are ways ruled out (a12, a18, a20, a21, a31, a33, a36, a37, b7, b11, b12), where no further axis is owed.
  Unknowns are **not known** or *not read* with a check named (e.g. the content process's memory limit).
* **B2 closed.** a35 (the page's own WebSocket), b15 (a Safari web extension, the page in Safari), a36 (WebKit's private
  interfaces, out by 2.5.1), a37 (no shared memory found, with the 230 files searched named, O133), A14 (Android's
  `content://`), and A7 now naming WebSocket.
* **B3 closed, on the fix's word for independence.** §9.4–§9.5 name one advocate per finalist (a1–a3, a13, c1, b1,
  a24); their five reports are on `claude/work-ledger` at `docs/queue/IPHONE-WAYS-COMPLETE-FIX/` (27–45 lines each),
  and §9.5 lists what each changed. That each helper wrote none of the others' cases is the fix's statement; the reports
  are separate files and argue each its own way.

## Quotes re-fetched (2026-12-23 17:08 UTC), each verbatim

* O131 (the Safari web extension page, its documentation JSON): all six quotes, including "Content scripts that are
  injected into web content cannot send messages to the native app extension" and "You can’t send messages from a
  containing iOS app to your web extension’s JavaScript scripts".
* O130 (the App Store guidelines, "Last Updated: October 16, 2026"): 2.5.1, 1.4.1, the IPv6, VPN and container quotes;
  O64's 4.2.
* O132 (Android `WebSettings`): both quotes.
* O134 (Apple documentation JSON): the Metal background quote, `presentsWithTransaction`'s and `hitTest`'s.
* O90: "all other threads attempting to use the same virtual machine must wait" (the `JSVirtualMachine` page).
* WebKit at `d34fe31ff`: `WebPageProxyIOS.mm` 603; `JSTypedArray.h` 148, 151, 162; `JSVirtualMachine.h` 39–42;
  `WebKitNamespace.idl` 31 (`Exposed=Window`); `WKNavigationDelegate.h` 164–167; `WebPageProxy.cpp` 2323, 18039, 18176
  (`stopAllURLSchemeTasks`); `WKUserContentController.h` 146–152 and `.mm` 255–262 (read-only memory mapped, not copied);
  `WebUserContentControllerProxy.cpp` 174–178 (every buffer handed to a new process); `WebTransport.idl` 28–30;
  `UnifiedWebPreferences.yaml` 8279–8291 (`status: developer`, `default: false`, `WebKit::defaultWebTransportEnabled()`,
  `disableInLockdownMode: true`); `WorkerWebTransportSession.cpp` 68–69; `NetworkTransportStreamCocoa.mm` 304–306;
  `WKURLSchemeHandler.h` 49–57. Each says what §9 says; "no back-pressure" from 304–306 is rightly *derived*.
  Not re-read here: what O133/O134 already mark as the advocate's and not re-read (`SharedBuffer.cpp` 140, wgpu).

## The counts

37 ways in (a) (a1–a37), 15 in (b), 5 in (c), as the answer says; 14 in Android's §9.2.

## The line doc, on a scratch merge

`9cecefb48` merged onto `claude/app-frameworks` (`67bb35c3d`) with no conflict; the gate's line-doc step: "line docs
within 12 288 bytes" (`docs/lines/app.md` 2 400). `scripts/check_links.py`: 3 unresolved, the same three as on
`claude/app-frameworks` alone, none in the files changed. Docs only: no comment budget at stake.

## Minors (for the row that gathers them)

* m1. Row order: a35 sits between a25 and a26 (beside its kin, but out of number), and c5 still before c4.
* m2. Several (a) cells give only some axes and lean on the shared defaults (e.g. a11 "as a10 … AS =", a30 "as a1");
  the defaults cover them, but a reader must look up to see it.

## Verdict

No blocker. **ready to merge: claude/app-options, 9cecefb48** (into `claude/app-frameworks`, by the coordinator).

## For the owner, in plain words

The fix did what the review asked. Every way on the list now says how often a frame is copied, which threads carry
it, whether a background worker can use it, what memory limit applies, what happens when the reader leaves the app
and returns, and which App Store rule matters. Where nobody knows, it says so and names the smallest simulator test
that would tell. The five missing ways are now on the list. Each finalist had its own advocate, and their reports are
kept. I fetched every new quote again from Apple, Android and WebKit, and each one is word for word. The counts add
up. Only two small ordering slips remain. It is ready to merge.
