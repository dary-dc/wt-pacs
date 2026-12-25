# LINK-SHARE-OR-PASS-FIX-REVIEW: findings

Reviewed 2026-12-25, blind (this session wrote neither the page nor the fix): `a82a0bf5a` on `claude/link-share-or-pass`
against its base `db6d70d5b`, draft PR 899 into `claude/app-docs-gather`. Read only; nothing run but `check_links.py`.
Source fetched at the tags the findings cite: Chromium `162.0.8239.0` (GitHub mirror), WebKit `WebKit-7626.1.17.10.8`.

## Each finding at its source line

* **B1, closed.** At `162.0.8239.0`: `big_buffer.cc:87-92` (inline `bytes_ = base::HeapArray<uint8_t>::Uninit(size)`
  when no shared memory is made; the threshold `kMaxInlineBytes`, `:53`), `big_buffer_mojom_traits.cc:56-59`
  (`return buffer.byte_span();`), `array_serialization.h:144` (`memcpy(data, input->storage(), …)`),
  `blink_transferable_message_mojom_traits.cc:172-183` (`BigBufferView`, then `copy_from`) are as the page quotes. The
  port reads **3 + D above 64 KiB, 4 + D at or below, a floor** at §The answer 1, 4 and 5, the §2.1 row, the §2.1
  paragraph ("only the message's size limit goes" corrected in place, the old words kept), §Fixtures (ipcz not read),
  the owner's paragraph, `docs/app/README.md` and `docs/lines/app.md`. No unqualified "3 + D" for the port is left.
* **m1, closed.** `aw_main_delegate.cc:255-257`: "Have the network service in the browser process even if we have
  separate renderer processes." then `content::ForceInProcessNetworkService();`, quoted exactly; labelled derived,
  marked corrected.
* **m2, closed.** `ReadableByteStreamController.cpp:324` (`memcpySpan(currentView->mutableSpan()…`) and `:364`
  (`transferArrayBuffer`) as quoted; `client/transport/ts/frame-session.ts:19-21,202-208` is `readMin` and its BYOB
  reader at this commit. §The answer 2, the §1.2 table and the §2.2 control row give 4 + D / 5 + D by BYOB; the iOS
  verdict (the scheme within one copy of the control) still holds with it.
* **m3, closed.** One §3 row for *WA* a15, out for the origin; `SharedBuffer.cpp:145-146,149,597-600` and
  `SharedBufferCocoa.mm:94-99` as quoted; counts labelled theory.

## Nothing else changed

The diff is three files: the page (every hunk maps to B1 or m1 to m3), `docs/app/README.md` one sentence (B1),
`docs/lines/app.md` one bullet (B1). `check_links.py`: 3 unresolved before and after, the same three, none in these
files. Line docs: all within 12 288 bytes, `docs/lines/app.md` 6 405. The gate was not run (a page-only change; the
brief's checks are the two above) and CI has not run on PR 899.

## Notes (no fix row)

* **n1** §1.1 now derives the network service in WebView's *browser* process; that the browser process is the app's
  process stays theory, as the page says, so §The answer 1's "runs in the app's own process" rests on one theory step.
* **n2** §The answer 2: "**5 + D** and 4 + D" follows the sentence's order (worker, then main thread) but reads
  backwards at a glance; "5 + D from our worker, 4 + D on the main thread" would be plainer.

No blocker. Not merged.

ready to merge: claude/link-share-or-pass, a82a0bf5a
