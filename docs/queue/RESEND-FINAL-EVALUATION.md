state: done
started: 2027-01-02 11:51 UTC
heartbeat: 2027-01-02 11:57 UTC
by: 58kZuEfX
outputs: claude/ordered-list-only c62644292a..eb9e5198e4, PR 1110; claude/work-ledger 2ce711655b (page, STORE-FREES-OLD-SERIES appended)

## Plan

Decided: reading and arithmetic only; client read at `claude/ordered-list-only` `5eef317407` (client unchanged since
`27eebeff2a`, which RESEND-HOW-OFTEN read); nothing built or run; no recommendation, the owner decides.
(1) WIRE.md §The list: the "Why `resend`" bullet replaced by a short table of C1–C8 from the corrected, reviewed
RESEND-HOW-OFTEN page (what happened, what the reader sees, how often or "not known", removable by the page), in
WIRE.md's style; one commit on `claude/ordered-list-only`, PR 1110 gets it.
(2) Large series: coded size of 1, 4, 10 GB series against the memory copy's 256 MiB and the store's quota, quoted
per browser (Chromium, Firefox, Safari/WebKit; MDN and vendor source), derived frames not kept and `resend` per pass back.
(3) The four alternatives at those frequencies: reader's cost, bytes a byte needed, code both sides, server state.
(4) One paragraph on what would change the answer. Page `docs/queue/RESEND-FINAL-EVALUATION/page.md`, two screens.
Checked by: every number labelled; each quote opened at its source today; each code line reopened at the commit.

## Resume

2027-01-02 11:53 UTC: WIRE.md table pushed (c62644292a, PR 1110). Next: page.md (large series, alternatives), then gate --quick, line doc, done.
2027-01-02 11:51 UTC: claimed. Next: the brief.

## Result

Done 2027-01-02: page `docs/queue/RESEND-FINAL-EVALUATION/page.md` (reading and arithmetic at `claude/ordered-list-only` `5eef317407`, client unchanged since `27eebeff2a`; nothing built or run).
(1) WIRE.md §The list: the cases of `resend` as an eight-line table, five marked removable by the page (`c62644292a`, PR 1110); the old bullet's "the memory window let it go" dropped (not a case, RESEND-HOW-OFTEN §0).
(2) Several-GB series (coded; no fixture, sizes only): with no store 73 / 93 / 97 % of a 1 / 4 / 10 GB series is not kept, and each pass back past the view's window names most of it in `resend` (derived). Browser quotas quoted from MDN (Chromium 60 % of disk, Firefox min(10 %, 10 GiB), WebKit 60 %, web views 15 %).
Found (read): the coded copy never frees a series and never asks `persist()`, so once earlier series fill the origin's quota every later series runs as if it had no store. Fix row STORE-FREES-OLD-SERIES and its review appended.
(3) Per pass back: `resend` no wait, 1.00×; a new connection 0.15–0.87 s a reversal (LIST-NEVER-TWICE arithmetic); the server's mark aged out, theory, a time a frame in the server and no per-frame ack over the WebSocket; no second copy ≥ 3 s each turn.
(4) It changes with the share of readers without a store and the real coded size of the series: both not known; the two report fields would tell.
Gate: `scripts/gate.sh --quick` stopped at prerequisites (the WASM client's build missing in this container; not built, per the procedure); line-doc size checked on a merge into `claude/release-v0` (12 288 B). CI on eb9e5198e4 was in progress at the end: read it on PR 1110.
For the owner: `resend` is rare on today's data and routine on multi-GB series for readers with no disk store (private windows, iPhone private tabs), and for every reader once old series fill the quota, a bug now queued. The decision stays yours.
