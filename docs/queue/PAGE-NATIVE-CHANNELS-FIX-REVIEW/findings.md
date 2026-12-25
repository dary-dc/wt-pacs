# PAGE-NATIVE-CHANNELS-FIX-REVIEW: findings (2026-12-25)

Reviewed: PR 853, `claude/page-native-channels` at `230602b40` (the fix's `08e72fe66`, a merge, and `230602b40`), against
`docs/queue/PAGE-NATIVE-CHANNELS-REVIEW/findings.md` B1, B2 and the fix's brief. Blind: this session wrote none of the
work, the review or the fix. Read only, as the work is; nothing run but the gate's two doc steps.

## B1, the iOS order: fixed

* `08e72fe66` is a true merge (parents `b982449c5`, `721af2dd9`), no rebase; `721af2dd9` is still the target's tip, so the
  branch holds it and the tree merged into the target is the branch's own tree.
* Target against tip: §6, summary points 1–5 and the target's plain words are byte-identical; what changes is point 6
  (added), §2's K-h row, §7, a limits line and the plain words' new paragraphs, as the brief allows.
* Point 6, §7.5's iOS paragraph, the plain words and the owner's decision now read from §6's order (the page kept first
  on an iPhone; no web view if refuted): K-h is one page-kept form the iPhone cell tries, the one left if the page fails
  on the paint or the decoded window, refuted with the rest on the engine's memory at rest; marked theory, provisional;
  each old sentence corrected in place with what it said. No sentence left stating "no web view first" on iOS but the
  correction notes and §6's own (target's) history line.

## B2, the missing channels: fixed

Every item of B2's list is placed: WebTransport from our worker on loopback (a row, A9); a dedicated worker's requests
(a row, A12, derived); `ServiceWorkerClient.shouldInterceptRequest` (a row, A10); `VpnService` (a row, A11) and
`NEPacketTunnelProvider` (a row, O122, *WA* a34); the text-only ones in one row with their *WA* rows, each checked to
exist in `ways-into-an-app.md` §9 (a8, a12, a14, a19, a32, A13, a27; `shouldOverrideUrlLoading` said to have none).

## Quotes the fix added, refetched 2026-12-25 05:10–05:20 UTC: all verbatim

* A9 (`w3c/webtransport` `index.bs`, main): line 879–880 `[Exposed=(Window,Worker), SecureContext]` / `interface WebTransport {`.
* A10 (ServiceWorkerClient): "If the return value is null, the Service Worker will continue to load the resource as
  usual. Otherwise, the return response and data will be used."; "called on a thread other than the UI thread"; API 24.
* A11 (VpnService): both sentences verbatim; API 14.
* A12 (Chromium `817a0baad7f167b4…`): `features.cc` `BASE_FEATURE(kUseAncestorRenderFrameForWorker, base::FEATURE_ENABLED_BY_DEFAULT)`;
  `dedicated_worker_host.cc` sets `frame = ancestor_render_frame_host` under that feature, else `nullptr`;
  `aw_content_browser_client.cc` "A service worker and worker subresources set nullptr to |frame|". The derivation
  (with a frame, the page's `WebViewClient`; without, the service-worker path) follows the two branches; derived, as labelled.

## Checks

* Line docs on the tip (= the tree merged into the target): all within 12 288 bytes (`docs/lines/app.md` 7 621).
* `scripts/check_links.py`: 3 unresolved on the tip, the same 3 on the target (`docs/av1/queue.md`, `docs/cloud-queue.md`), none in these files.
* Nothing outside the brief: `08e72fe66..230602b40` touches only `routes-without-a-link.md`; the merge brought the target's `docs/app/README.md` and the line doc's state line.
* The full gate not run (docs only); CI did not run (no check run on `230602b40`).

## Minors (no fix row; for the row that gathers minors)

* m1. PR 853's body still says "placed in the order (iOS ahead of the page with its link…)": the order B1 retracted.
  Its bullet should read "(iOS: one of the page-kept forms the iPhone cell tries, the one left if the page fails on
  drawing or memory; Android beside the others after K-e; provisional)". The fix's Resume named the body as next; it
  was not changed.
* m2. §7.2's dedicated-worker row gives threads and copies "as above", which points at the loopback WebTransport row;
  a request the app answers takes the scheme's row (a pool thread, 4–5 copies, *LL*). No conclusion rests on it.
* m3. The text-only row cites "A13", *WA*'s Android row, beside this page's own sources A1–A12: write "*WA* A13".
* m4. The earlier m1 (`executeJavaScript` "androidx 1.16.0", came in 1.16.0-alpha03) stands; harmless.

ready to merge: claude/page-native-channels, 230602b40 (not merged here, by the brief).
