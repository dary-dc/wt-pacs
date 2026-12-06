state: done
started: 2026-12-06 01:26 UTC
heartbeat: 2026-12-06 01:31 UTC
by: qUDoxJvZ
outputs: claude/transport-line at fd0c9a912 (from main ab2cc0fb0), docs only; no PR (the row names none); V0-INVENTORY.md §1 corrected here; TRANSPORT-LINE-REVIEW appended
## Resume
Done 2026-12-06 01:31 UTC. Nothing left; TRANSPORT-LINE-REVIEW is due from 12-06 02:00 (blind). Then the branch joins RELEASE-1207.

## Result

**The transport line exists** (`docs/lines/transport.md` on `claude/transport-line`, `scripts/check_links.py` 0 unresolved; *corrected 2026-12-06 by TRANSPORT-LINE-FIX*: it was 2 unresolved at `fd0c9a912`, the two `claude/transport-arms:` paths moved without their prefix, 0 again at `8f1f8af9c`):

1. **The figure**: two WebTransport sessions (the view server :4433, the exact server :4434), each a control stream up
   (asks, a fill, the opening ask in the URL) and one shared media stream down (an envelope a frame); the client orders,
   an ask ends the fill. Checked against `deploy/compose.yml`, `downloader.js:29`, `transport/design.md`, `design/wire.md`.
2. **Decided**, one line each with its document; **Open**, T1-T11 each with its evidence labelled (measured, derived,
   theory, source), what decides it and what it needs; the gaps; in flight, PRs (391, 403, 473, 491, 492), owed runs,
   what waits for the owner. Row names stay in the ledger: V0-INVENTORY.md §1 now lists the rows owning each T and gap,
   and the six gaps with no row (goodput at run time, several series on one link, ECN, data use, a mobile NAT, reordering).
3. **Moved, not copied**: the codecs line's transport comparison and network mode, PRs 391 and 403, the GET path
   question; the client line's `bbr` reading and cellular arm; both now point at the transport line. The lines' index has its row.
4. **Corrected in V0-INVENTORY.md §1** (checked at source): T3, PR 473 was faster on jumps (x0.15-0.58) and slower only in
   the fill after a jump on deep queues (x1.06-1.07; x1.06-1.12 in seven cells with a 6 MiB window); T6, on the clean link
   the first picture was not conclusive (fill and scroll tie); T10, 434 KB only on a list visit with an empty cache; the
   exact frame's pause (Amendment 12) is decided but in no release, an off switch on `claude/exact-levers`. Every other
   number of §1 matched its source.

Fixtures and limits: nothing run; every number is a cited source's, with that source's fixtures (4-core cloud
containers, headless Chromium, a userspace relay capped at 100 Mbit/s, `dbts_b1`, one phone on one home Wi-Fi).

**For the owner, in plain words.** Transport now has its own page of work, like the client and the codecs. It opens with a
drawing of the wire: the viewer opens one connection to the server of the compressed view and, when you press Lossless, a
second one to the lossless server; on each, the browser sends its requests up one channel and the frames come down
another, one after the other, in the order the browser asked. Then it lists what is settled and the eleven open questions,
each with what we know, how sure we are, and what would settle it. Six of the eleven wait for a server a phone can reach
over a real network. Checking every number against its source found four lines of the inventory slightly wrong; they are
corrected in place. No decision is asked of you here.
