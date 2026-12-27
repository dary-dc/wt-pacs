state: done
started: 2026-12-27 02:18 UTC
heartbeat: 2026-12-27 02:24 UTC
by: ue5t3xxb
outputs: docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS-FIX-2-REVIEW/findings.md at 7e8a9ed48; PR 1023 not ready: FIX-3 appended

## Plan

Decided: a blind reading of `c1dc5f7c1..1c5b98881` on `claude/safari-paint-documented-ways` (PR 1023), nothing run.
(1) WebKit's `safari-7625.2.8.18-branch` (`d953bbedb`) fetched blobless; every line the fix cites re-opened there
(`WebGLRenderingContextBase.cpp:868–891`, `ImageBuffer.cpp:245–265, 283–286`, `RemoteImageBufferProxy.cpp:431–438, 495–499`,
`PlaceholderRenderingContext.cpp:63–66`, D's path). (2) Each hunk mapped to B1, m1 or m2 of the fix review; any hunk
outside them is a finding. (3) Every changed claim struck or marked *Corrected* in place; theory labelled.
(4) bugs.webkit.org 332832/332839 titles and quote re-read (m1); no row name left in `docs/` (m2).
(5) The line-doc size step on a scratch merge onto `claude/safari-bitmap-handoff`. Ends "ready to merge" or fix rows.

## Resume

2026-12-27 02:22 UTC: 02:40 cited lines re-read at d953bbedb: C's two copies hold; found the placeholder's layer copy (PlaceholderRenderingContext.cpp:56–59, tryCopyToLayer clones) and D's page paint copy (bitmaprenderer does not delegate display, HTMLCanvasElement::paint draws the buffer): §3–§5 'second copy D does not' refuted; next: m1 REST, m2 grep, size step, findings, done with fix rows
2026-12-27 02:18 UTC: claimed. Next: the brief.

## Result

Not ready to merge: `claude/safari-paint-documented-ways` `1c5b98881` (PR 1023, draft into `claude/safari-bitmap-handoff`), a blind reading, nothing run on a browser.
Findings: `docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS-FIX-2-REVIEW/findings.md` (`7e8a9ed48`). Every line the fix cites re-read at WebKit `d953bbedb` holds as cited; each hunk maps to B1, m1 or m2; every changed claim corrected in place; m1 and m2 closed; nothing else changed.
B1 (theory, WebKit source at `d953bbedb`): the new cost cells count only part of each side. On the worker, `setPlaceholderBuffer` first calls the layer delegate's `tryCopyToLayer`, which Cocoa always has: one more clone, then a flush and copy or a copy message (A and C). On the page, a `bitmaprenderer` canvas does not delegate display, so `HTMLCanvasElement::paint` draws its buffer at each rendering update: D's second copy, with no waiting call. So "a second copy D does not" (§4, §5) is refuted. What survives: C has more copies than D and a waiting call on the worker; D does its work on the page's thread. The recommendation (D) and "C measured not held" are untouched.
Appended: SAFARI-PAINT-DOCUMENTED-WAYS-FIX-3 and its review.
Line-doc size step on a scratch merge onto `claude/safari-bitmap-handoff`: passes, `docs/lines/client.md` at exactly 12 288 bytes. Gate not run: one Markdown page, no code; CI did not run. Line doc not touched (a review that does not merge; it is at its limit).
For the owner: the page now says PR 796's way copies each frame one extra time. WebKit's code shows both ways copy more than the page says. PR 796's way copies more and makes the worker wait. MDN's way copies once more on the page's side and never waits. The advice, MDN's way, stands. Which way is faster is not measured.
