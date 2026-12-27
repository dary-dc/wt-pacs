state: started
started: 2026-12-27 19:53 UTC
heartbeat: 2026-12-27 19:53 UTC
by: VhfqfXgS
outputs: (none yet)

## Plan

Decided: which of four arms the demo runs (`bbr`, `bbr-bound`, `cubic-restart`, each at a 240 000 B start, and `cubic-restart` at its own 12 000 B), and the two for the phone sitting. Server cost reported, not weighed.
1. One build: `claude/release-next` `edf816bd5`'s server and client (the rig tree `claude/first-flight-pause-short-queue` `751595282`, server and client identical, with `claude/relay-bytes-balance` `b934dbec1` merged locally for the relay's sent bytes). Each row carries its banner.
2. Rig: `lab/controllers-same-start/run.mjs` on `claude/controllers-same-start` (`lab/release-whole/run.mjs` with this row's eight links, five cells, queue sojourn and server CPU per visit); a 16-frame synthetic series (`fixture.py --frames 16`, 15.5 MB) so a lossy fill ends inside 90 s.
3. Protocol at `docs/queue/CONTROLLERS-SAME-START/protocol.md` pushed before the first counted visit: seed, order, 6 rounds per link, predictions, the smallest difference from earlier rows' spread, the 5-of-6 rule, the phone rule.
4. Run link by link, rows pushed as each link lands; then summary, page, table, PHONE-SITTING-C restated, grep of docs/app, docs/native, docs/client for earlier figures.
Checked by: banners per arm, void/error counts, the summary recomputed from the rows by a script committed beside them.

## Resume

2026-12-27 19:53 UTC: claimed. Next: the brief.

## Result
