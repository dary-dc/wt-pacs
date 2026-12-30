state: done
started: 2026-12-30 21:48 UTC
heartbeat: 2026-12-30 21:53 UTC
by: FSi1aDD7
outputs: ledger docs/queue/LIST-ONLY-MESSAGE-REVIEW/findings.md at 629a6e7616; fix rows LIST-ONLY-MESSAGE-FIX, -FIX-REVIEW; nothing built

## Plan

Blind review (§Reviews of queue-measure-2026-12-22.md) of `docs/queue/LIST-ONLY-MESSAGE/page.md` at a0ee8ac1b2 against its brief and plan.
(1) Each read claim checked at `claude/ordered-list` 36a13101a6 in the cited code: the cases (failed decode withheld, let-go frame, bad kept copy, no store, exact frame, WebSocket), the server's bit, the stall and re-dial.
(2) Each way weighed: is what it says on the wire, in memory and what can go wrong right; any way missed; the LEANER §1 correction.
(3) The proposal (`want {order, forget}`): can a frame be sent twice or never; the exact frame as entry n+i; the "gives up" list complete; the line estimate labelled.
(4) Standing rules: theory/read labelled, fixtures named, the owner's plain prose, the same-day action rule (No fix row claim).
Ends "holds" or fix rows (a fix row and its review appended to the queue file). Nothing built.

## Resume

2026-12-30 21:52 UTC: 2026-12-30 21:51 UTC: read the page and checked it at claude/ordered-list 36a13101a6; one blocker (the page's state under C/C′ drops landedHere) and three minors found; next: write docs/queue/LIST-ONLY-MESSAGE-REVIEW/findings.md, append the fix row and its review, ledger.py done
2026-12-30 21:48 UTC: claimed. Next: the brief.

## Result

Fix rows: LIST-ONLY-MESSAGE-FIX and LIST-ONLY-MESSAGE-FIX-REVIEW appended (`docs/queue/LIST-ONLY-MESSAGE-REVIEW/findings.md`, ledger 629a6e7616). Blind review of `docs/queue/LIST-ONLY-MESSAGE/page.md` at a0ee8ac1b2, read against `claude/ordered-list` 36a13101a6. Reading and theory only, nothing run.
Holds (read): a failed decode is withheld and never asked again, so the correction of LEANER §1 row 1 is right; a frame skipped by the server's bit stalls for at least 3 s and then moves the page to the WebSocket; the bits, `ASKS_AHEAD`, `Next::Tiles` and the exact band sit where the page says; the cited figures recompute; the control stream is ordered on both carriers, so C's "never twice" holds once the page knows what landed.
B1: row C and §3 say the page's set of forgotten frames "replaces `landedHere`". But `forget` needs the frames that landed in this connection. Without them the page either never names a frame (3 s stall, then the WebSocket) or names one still on its way (sent twice). `landedHere` stays, and it is the only state needed.
m1: the exact decoder's loss (`replace` → `fail` lost → asked again) is a case missing from §1's table. m2: the transport contract (`client/contract/`) and the telemetry wrapper also speak `request_frame`. m3: `forget` brings back the `again` field removed on 12-30, now under a once-after-landing rule, and the page should say so.
No row waits on LIST-ONLY-MESSAGE, so no needs changed. There is no output branch, so no line doc was updated.
For the owner: the page's yes and its proposal stand. One sentence of it would make a build lose track of which frames it received. A short fix row corrects that and three gaps. Nothing is built.
