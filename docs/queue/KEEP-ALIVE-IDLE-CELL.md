state: done
started: 2026-12-25 20:30 UTC
heartbeat: 2026-12-25 21:08 UTC
by: AAqPRQWW
outputs: claude/keep-alive-idle-cell 7513a1e56, draft PR 917 (CI green)

## Resume

2026-12-25 20:42 UTC: 21:45 draft PR 917 into claude/release-v0 at 7513a1e56; line doc updated; local gate stopped at prerequisites (WASM client unbuilt; building it fetches tools), lab/phone tests, comment budget, links, settings guard, line-doc size passed. Next: CI's gate on 7513a1e56, then ledger.py done.
2026-12-25 20:39 UTC: 21:25 page pushed (980a5966d, docs/transport/evidence/keep-alive-on-a-phone.md) before any run; README §Cell K, design.md Open line. Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/KEEP-ALIVE-IDLE-CELL/gate.log), draft PR into claude/release-v0, line doc transport.md, done.
2026-12-25 20:37 UTC: 21:10 cell K and the h step pushed (9ceeae124), tested, 10 mutants caught. Next: lab/phone/README.md §Cell K, docs/transport/evidence/keep-alive-on-a-phone.md (the pre-registered page), design.md Open line, gate, draft PR into claude/release-v0.
2026-12-25 20:34 UTC: 20:50 inputs read (CHOICES page §10, the ADR, quinn-proto 0.11.19 source: keep-alive timer resets on every packet received, viewer_cells.py, sitting C's host steps). Next: branch claude/keep-alive-idle-cell from release-v0 f238db911: docs/transport/evidence/keep-alive-on-a-phone.md, cell K and an h step in lab/phone/viewer_cells.py, tests, gate, draft PR.
2026-12-25 20:30 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: `docs/transport/evidence/keep-alive-on-a-phone.md`, pushed before any run (980a5966d); cell K and the hold step `hS` in `lab/phone/viewer_cells.py` (9ceeae124), tested, 10 mutants each caught; draft PR 917 into `claude/release-v0` at 7513a1e56. Nothing run.
Found (*source*, quinn-proto 0.11.19 `connection/mod.rs`): every packet quinn receives resets its keep-alive timer, so a browser that pings every 15 s (desktop Chromium 141, *measured* in the ADR) keeps the server's 20 s keep-alive from ever firing. The brief's premise (the off arm redials after 30 s) is then H-a, against H-b (*derived*: both sessions live, the wire the same); the cell tells them apart first.
The cell: two servers on the lab host (off: today's flags; on: 20 s keep-alive, 60 s idle), 6 pairs a link, Wi-Fi then mobile, a 120 s read on frame 0 then Lossless; measured the press's wait, deaths in the read, the server's packets over it, and the radio by `batterystats` under the charger's override (the sitting keeps the phone on the charger, so the charge counter cannot be read). About 85 min, at most 1.0 GB of mobile data; proposed after the HTTP/3 GET sitting and before the probe's.
Gate: run here up to its prerequisites (the WASM client is unbuilt in this container; building it fetches tools); lab/phone's tests, the comment budget, links, the settings guard and the line-doc size pass; CI on PR 917 green at 7513a1e56 (gate lab, gate product, deploy, parts, gate-passed).
Fixtures and limits: none run; the protocol's are one Android phone, one Chrome, home Wi-Fi, one carrier, `dbts_a1`, two servers on one host; no iPhone.
For the owner, in plain words: on a computer Chrome keeps a quiet connection alive by itself, and our server holds back its own keep-alive whenever it hears from the browser. If the phone's Chrome does the same, turning the flag on changes nothing; if not, the reader's Lossless after a long look waits for a new connection. One 85-minute evening finds out which and, if it matters, what it costs in radio.
Owner decisions: the lab host's ports 4434-4435 reachable from the phone; this cell's evening (its own, or after cell C's).
