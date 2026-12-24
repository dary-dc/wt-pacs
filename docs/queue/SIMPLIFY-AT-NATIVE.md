state: done
started: 2026-12-24 21:57 UTC
heartbeat: 2026-12-24 22:04 UTC
by: ZxnAFULj
outputs: claude/native-transport-decision 08b7191b8, PR 823; claude/work-ledger b3ac07e44 (SIMPLIFY-NOW held)

## Resume

2026-12-24 22:04 UTC: §7 pushed at 08b7191b8 on claude/native-transport-decision (line doc within size on the merge into claude/app-options); next: append the held now-list row and its review, update PR 823, done
2026-12-24 21:57 UTC: claimed. Next: the brief.

## Result

`docs/app/decision.md` §7 and the table's row 7, on `claude/native-transport-decision` at `08b7191b8`, PR 823 updated; a list, no code, every count read at `a241c0f99`; nothing built or run.
Each piece made for WebTransport or a browser, with its lines, what still uses it once the native part exists, what lets it go, and whether the way back to WebTransport wants it back. Covered: `?ask=`, the certificate hash, the HTTP/3 layer, the lab's switches, `end_stream`, `end_session`, the second session for the exact series, and the page's re-dial and timers.
Found: native removes little by itself. What a browser needs is also the way back, so it stays until the owner closes the way back. Only then do about 190 lines and the patched crate go.
Found: a raw QUIC session names no series. Under `--root`, which the deployment runs, every one is refused today. The native part also pins a hash only, but the deployment's certificate is a real one.
Found: the address's `fill:A-B` is read in two places and written in three, and the two readers have drifted: the relay still serves `frame:N`, which the server dropped on 12-22.
Proposed: one definition of the ask, its text in `common/fod`. On raw QUIC the address goes as the first message, so the native part copies it and parses nothing. There is one re-dialer, the page's: the native part never re-dials on its own.
Now (appended as SIMPLIFY-NOW and its review, both held for the owner's yes): `end_stream`, the recycle with `--stall-after-bytes`, `--opening-ask`, `frame:N`, the ask's text in one place.
Limits: read from the code only. Two parts are theory: the cost of two stacked re-dialers, and that the default origin rule refuses the app's page.
For the owner: going native does not shrink the product by itself, because the browser parts are also our way back to the browser. What makes it smaller is removing what nobody uses today, which can happen now with your yes, and later dropping the way back if you choose to.
