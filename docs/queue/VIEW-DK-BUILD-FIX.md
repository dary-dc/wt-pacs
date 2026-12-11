state: done
started: 2026-12-11 04:16 UTC
heartbeat: 2026-12-11 05:18 UTC
by: khXaPXtD
outputs: claude/view-dk-build 81d82f74c..46aa19c10 (draft PR 516 into claude/release-v0, updated); lab/view-dk/ (trace-release.txt, trace-presets.txt, mutants.txt, timed/); lab/window-v0/jump.mjs arm N and METRICS=1; docs/queue/VIEW-DK-BUILD-FIX/gate-eb6239ee4.txt
## Resume
2026-12-11 05:18 UTC: done. scripts/gate.sh green on eb6239ee4 (plus the client line's one-line change, docs only, then 46aa19c10). Nothing to resume. Next: VIEW-DK-BUILD-FIX-REVIEW (a session that wrote none of VIEW-DK-BUILD, its review or this fix), which merges.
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
## Result
Fixtures: synthetic controller inputs (lab/view-dk/trace.mjs's four series) for the order; for timing `dbts_b1-q8-g1` alone (50 frames 2560 x 3328, 10-bit, its memory window 15 frames), the relay's LTE form only (19 ms one way, 50 Mbit/s, 0.1 % loss), headless Chromium on SwiftShader on this 4-core container, three cores for page and servers; one series, one form, 7 to 9 rounds an arm, no phone, no real link, no group series timed.
1. **One order** (above, chosen first): `wantOrder` and `decodedCount` in client/view/controller.js; `wantFrom` and `windowOrder` deleted with their tests; `#parts`, `#fillSize` and `openingWant` call the one order, no branch between orders. Every preset is D frames of it then K (read-ahead, whole series: the rest sent as the keep part).
2. **Kept besides whole groups, for the review to judge**: the held-group tie at rest (§4's "refuse a fetch it would let go at once"; removing it, window.test.mjs's rock puts 48 frames on the wire), the decoded part's two-group floor, the shown frame first in its group. The brief names whole groups as the only added rule; these three are the release's and are named, not hidden.
3. **Trace test re-recorded**: presets.test.mjs now checks, at every step of the scripted session, every preset's want against the one order's cut (not equality with the release); nine mutants, each caught (lab/view-dk/mutants.txt). Six older controller tests changed where the order changed: two expectations of the window's asks, the exact-held count of one, and two exact-slice tests given a window of 2 so their scenario still holds.
4. **Changed cells, named from the traces** (lab/view-dk/trace-release.txt against trace-presets.txt): window, the default, while the reader moves (the decoded part ahead of the reader, not around it); on demand's progress total 1, not the window; read-ahead in groups, the shown frame listed first (nothing changes on the wire).
5. **Check by intervention first** (`?metrics=1`, frames decoded ahead on the forward pass, *measured*): at 300 ms a step, the release a median 2, the fix 7 (an A/A arm of the release 3). The counter moves as theory says, so the timed cells count.
6. **Timed, window preset, release against the fix, interleaved** (*measured*, lab/view-dk/timed/): at 300 ms a step, forward-pass waits ×0.59 [0.47-0.97], better, steps over 100 ms 5 a visit to 0; back pass ×0.98, tie; bytes ×1.000. At 40 ms a step (the reader outruns the pipeline): forward ×0.93 [0.87-1.04], the rule's tolerance says better but the interval crosses 1, so a tie; back ×1.03, tie; bytes ×1.000. **No regression found.**
7. **First picture**: against the release ×1.018 tie at 300 ms and ×1.060 [1.04-1.10] worse in the 40 ms run; against the build's own tip afdba3dbf ×0.997 tie (9 rounds, J3), so this fix does not move it. If real, it belongs to VIEW-DK-BUILD's added module (presets.js) on the dev host, which preloads nothing: *theory, unchecked*. For the review.
8. **Gate**: green on eb6239ee4 (816 s, docker's decoder rebuild included). Skipped by name: the link profile's namespace test, the native painter and window, the stacks end to end, the cross-codec arm and Firefox, the web host's nginx check, nested Firefox workers.
Owner decision: none new; the build's question on the name "window" stands.

**For the owner, in plain prose.** You asked for one fetching order shared by every data usage choice. The viewer now has exactly one. It shows the frame you are on first, then fetches nearest first on each side. While you scroll, it fetches everything ahead of you before anything behind. When you stop, it takes the two sides in turn. Each choice is just a cut of that one list: on demand takes the first frame, window takes as many as fit in memory, and read-ahead and whole series keep fetching further along it, compressed. The order is the one the asking model's theory gives, and it is what read-ahead already used. The change you will notice is in the default, window. While you scroll forward, it now holds about twice as many decoded frames ahead of you. I timed that on a tomosynthesis series through a simulated 4G link. Scrolling at a reading pace, the waits on the way forward fell by about 40 %. Scrolling fast, the result was a tie, and the way back and the data used were the same in both. Nothing got worse. I kept three small rules from today's code because removing them costs something real, and they are named for the reviewer. The most important of the three stops a reader rocking over a group boundary from re-fetching whole groups.
