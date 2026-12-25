Done 2026-12-25, blind, read only: `a82a0bf5a` on `claude/link-share-or-pass` (draft PR 899 into `claude/app-docs-gather`)
against `db6d70d5b`. B1 and m1 to m3 each closed at their source lines, checked at Chromium 162.0.8239.0 and
WebKit-7626.1.17.10.8: the port is 3 + D above 64 KiB and 4 + D (a floor) at or below everywhere the page, the app README
and the line doc state it; WebView's in-process network service quoted at `aw_main_delegate.cc:255-257`; iOS's BYOB read
+1 with the client's `readMin`; the `loadFileURL` file route a §3 row, out for the origin. Nothing else changed (three
files, every hunk mapped); `check_links.py` 3 unresolved before and after; line docs within size. Gate not run, CI not run
on PR 899. Notes n1, n2 (wording, no fix row): `docs/queue/LINK-SHARE-OR-PASS-FIX-REVIEW/findings.md`. Not merged.
ready to merge: claude/link-share-or-pass, a82a0bf5a

For the owner, in plain words: the correction to the counting page is right. The app's channel ties the browser's own
connection for big pieces and costs one copy more for small ones; shared memory still wins. Nothing here needs you.
