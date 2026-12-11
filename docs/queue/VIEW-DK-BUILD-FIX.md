state: started
started: 2026-12-11 04:16 UTC
heartbeat: 2026-12-11 05:02 UTC
by: khXaPXtD
outputs: claude/view-dk-build 81d82f74c..f54a4feea+ (the one order, tests, nine mutants caught, docs)
## Resume
2026-12-11 05:02 UTC: timed runs done and pushed (lab/view-dk/timed/: scroll-300, scroll-40, open-vs-build, each with its summary). scripts/gate.sh running (log in the session's scratchpad; PATH with ~/.cargo/bin, CHROME_PATH=/opt/pw-browsers/chromium, NODE_PATH=$(npm root -g), PYTHON=lab/av1/.venv/bin/python with ingest/requirements.txt, dockerd started). Next: the gate's result, docs/lines/client.md, the result.
2026-12-11 04:50 UTC: the scroll at 300 ms pushed (lab/view-dk/timed/scroll-300.jsonl, -summary.txt: forward waits x0.59, back and packets a tie). Running the scroll at 40 ms (same command, DWELL_MS=40, OUT scroll-40.jsonl). Next: its summary, scripts/gate.sh, the draft PR's update, the result.
2026-12-11 04:33 UTC: f54a4feea pushed (docs, lab/view-dk/mutants.txt: nine mutants, each caught). Building for the relay run: series-server, ingest tools, wasm-pack done; wasm client, dev cert, demo-series dbts_b1 building. lab/window-v0/jump.mjs gains arm N (the head, default preset) and METRICS=1 (decodedAhead on S's forward pass). Next: PARENT=/tmp release worktree, V0=this tree, ID=dbts_b1-q8-g8, CELLS=S, ARMS=P,N,AA, FORMS=LTE, DWELL_MS 300 then 40, METRICS=1.
2026-12-11 04:24 UTC: 81d82f74c pushed: wantOrder and decodedCount replace wantFrom and windowOrder; unit suites green. Next: mutants, the relay timing of the changed cells (rule below, written first), docs, scripts/gate.sh.
2026-12-11 04:16 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled or due, DECODE-FAIL-RANKED-FIX and H3-ASK-FILL-RERUN running; docs/queue-client-2026-12-09.md: this row first due). Next: read claude/view-dk-build and ask-model.md §1, §3.1; choose the one order in this file first.
## The one order, chosen before any timing
**The order** (client/view/controller.js `wantOrder`): the frame shown, then the rest of its coded group, then the groups by
distance, nearest first on each side; while the reader moves (two steps agreeing, today's `toward`), every group ahead
before any behind; at rest, the two sides in turn, the later first at equal distance, and a group the last want decoded
ranked one frame nearer. Every preset cuts it: on demand its first frame; window its first D frames (D the memory window),
in whole groups past one frame, at least two; read-ahead and whole series the same D decoded and the rest sent as the keep part.
**Why, from docs/client/evidence/ask-model.md** (quoted): §3.1 "each side is sent nearest-first whatever the reader does
[...] What is left to choose is how the two sides interleave"; §1 item 2 "Letting go behind first while the reader moves,
and centred while the reader dwells, is the best or tied-best arm in every case of §5's simulation (derived, not measured)";
§4 "scroll: s → p first, then ahead of p. dwell and after a jump: behind and ahead in turn", and the hold: "refuse a fetch it
would let go at once". So: moving, the reader's side first (behind is what the hold lets go first, so it is wanted last);
at rest, the sides in turn. It is read-ahead's order of the release (`windowOrder`, ask-model.md §12.1), kept; `wantFrom`
is deleted. **Theory, not measured here.**
**Two rules besides whole groups, kept and named for the review** (the brief says whole groups is the only added rule):
(a) a group the last want decoded ranks one frame nearer at rest: §4's "refuse a fetch it would let go at once"; without it
client/view/window.test.mjs measures a rock over a group boundary putting 48 frames on the wire where it puts none (it was
removed and the test failed: "W = 15, rocking over 11|12: 16,...,7"); (b) the decoded part is at least two groups past one
frame (the release's, so a group boundary is crossed held). (c) The frame shown is listed first in its own group: the
release's `windowOrder` could list a neighbour first at rest (trace: read-ahead n64 at 4 sent "5,4,6,..."); the downloader
fetches a group from its keyframe either way.
**Where it changes the release's asks** (lab/view-dk/trace-release.txt against trace-presets.txt, same driver): (1) window,
the default, while the reader moves: the decoded part runs ahead of the reader (at 5 going forward, 5-8 held, not 4-7 around
it; n120 w27 at 2: 2..28, not 0..26); a series the window holds is filled ahead first, then behind; (2) on demand: the
progress total is 1 (the cut), not the memory window; (3) read-ahead and whole series in groups: the frame shown listed first
in its group (no change on the wire). On demand's asks, and read-ahead's at rest and moving, are otherwise unchanged.
**The timing rule, written before any run**: cells S (a pass to the last frame and back, one step per DWELL ms after its frame
is shown) at DWELL 300 and 40 ms, window preset, release (claude/release-v0) against this branch, interleaved, on the relay's
LTE form; the metric each step's wait (shown minus asked), its median and p90 a visit, and the visit's packets. **The check by
intervention first**: the counter that theory makes firm is `?metrics=1`'s decodedAhead while moving forward: the release
about w/2, this branch about w − 1; a run where it does not differ counts for nothing. A ratio outside the A/A arm's noise
band is a difference; a worse one is reported as a regression.
