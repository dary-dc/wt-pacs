state: done
started: 2026-12-25 20:09 UTC
heartbeat: 2026-12-25 20:11 UTC
by: njGt69m3
outputs: claude/link-share-or-pass, a82a0bf5a, PR 899 (reviewed, not merged)

## Plan

Decided: review only, blind (this session wrote none of the fix); not merged. Steps, simplest first:
(1) Diff `db6d70d5b..a82a0bf5a` on `claude/link-share-or-pass`: the files touched are the page, the line doc, nothing else.
(2) B1: the port given as 3 + D above 64 KiB, 4 + D at or below, ipcz crossing named as not read (4 a floor), at §The answer 1,
§2.1, §5 and the owner's paragraph; "only the message's size limit goes" corrected in place. Check the cited lines at
Chromium 162.0.8239.0 (`big_buffer.cc`, `big_buffer_mojom_traits.cc`, `array_serialization.h:144`, the mojom traits).
(3) m1 `aw_main_delegate.cc:255-257` quoted, label derived; (4) m2 `ReadableByteStreamController.cpp:324` at the WebKit tag,
`readMin` in the client; (5) m3 one §3 row for a15, out for the origin, counts theory.
(4) No other line moved: every hunk mapped to B1/m1-m3; `check_links.py` and line-doc size no worse than the base.
Ends "ready to merge: claude/link-share-or-pass, <commit>" or fix rows with their review.

## Resume

2026-12-25 20:10 UTC: B1 and m1-m3 checked at Chromium 162.0.8239.0 and WebKit-7626.1.17.10.8 (all hold at their lines); check_links 3 before and after; next: findings.md in docs/queue/LINK-SHARE-OR-PASS-FIX-REVIEW/, then ledger.py done
2026-12-25 20:09 UTC: claimed. Next: the brief.

## Result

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
