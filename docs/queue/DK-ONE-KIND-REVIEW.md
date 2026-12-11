state: done
started: 2026-12-11 16:47 UTC
heartbeat: 2026-12-11 16:51 UTC
by: cFUnesZP
outputs: this file (findings below); the fix rows DK-ONE-KIND-FIX and DK-ONE-KIND-FIX-REVIEW appended to docs/queue-client-2026-12-09.md; nothing changed on any other branch, nothing built, run or timed
## Resume
2026-12-11 16:51 UTC: done. Nothing left. Two blockers (B1, B2), so the fix row DK-ONE-KIND-FIX and its review are appended.
2026-12-11 16:47 UTC: claimed. Blind review of DK-ONE-KIND (claude/dk-simplify d2ab3f1de, docs/design/dk-simplify.md §7) against claude/release-v0 7c5d22c4a. Skipped in table order: H2-ARM-RUN-REVIEW, TCP-IDLE-CHECK-REVIEW, PHONE-ROUND-SITTING-RANKED-REVIEW, BBR-RATE-CAP-BUILD-REVIEW (BBR-RATE-CAP-BUILD blocked, not done), H2-ARM-EXT and its review, BBR-FILTER-FIX-REVIEW, BBR-CUBIC-RANDOM-REVIEW (needs not done).

## Result

Reviewed: `claude/dk-simplify` `d2ab3f1de` (DK-ONE-KIND: §7 of `docs/design/dk-simplify.md` and the dated corrections in §2-§4),
against its fixture tree `claude/release-v0` `7c5d22c4a` (the release's tip at review time). A session that wrote none of
DK-SIMPLIFY, its review or DK-ONE-KIND. Labels: (D) derived from the code, `git` or arithmetic; (T) theory; nothing measured.

**Verdict: two blockers**, both in what the owner reads, both one-paragraph corrections; the design itself (§7.1-§7.4,
§7.6-§7.8) holds against the code as written. Fix row DK-ONE-KIND-FIX appended.

**Checked and holding (D).** Every line the page cites points where it says: `planner.rs:44` (`Fill.served`), `:96` (`pop_front`),
`:97-99` (the fill ended on any message), `link.rs` `fill_priority`/`take_priority`/`take_ask_priority` (lines 199-215, ~14 with
their docs ✓); `downloader.js:38/:352/:582/:621` (`asksInFlight`); `FILL_WINDOW = 4 << 20` (`read_path.rs:28`); both test names
exist (`planner.rs:235`, `server.rs:2593`). `planner.rs` above its tests: 137 non-blank non-comment lines (page 136). Downloader,
re-counted non-blank by function range: `ask` 28 (29 with its doc line), `requestOnce`+`onWire` 11, `waitedOn` 6 and
`forgetEnded` 11 with docs, `askFor` 12: the page's −78 +16 ✓ within ±15 %. Session: `armWaiter` 18, `failWaiter` 6,
`takeWaiter` 8, `requestFrame` 13, `onHead` plumbing ~6: 51 ✓. `downloader.test.mjs`: 137 `check(`, 33 naming a fill or run ✓.
Wire: `request_frame` for 48 is 33 B + 4 B length = 37 ✓; a `run` 41-42 B + 4 ✓ (~46); 50 × 37 = 1 850 B, 8·10⁻⁵ of 23.2 MB ✓.
`D_min = ⌈0.95·(1 + RTT/Tf)⌉` (`adr/reject-server-ordering.md:49` ✓): all ten cells and five BDPs of §7.6 reproduced; 4·206/1031
= 0.80 ✓. DECODE-FAIL-RANKED's 5 of 30 / 0 of 30 quoted correctly. The opening ask (`WIRE.md` §The opening ask), refusals
(`planner.rs:106`), and §7.2's "any message in hand ends the fill" ✓ verbatim. Corrections of DK-SIMPLIFY-REVIEW reproduced:
m1 (`6bb646a06`, `a82f03101` ancestors of `7c5d22c4a` ✓), m3 (39 files under `docs/`, 21 outside ✓), n1 (`stream_frames` 16/26
directories, with `fillFrames`/`StreamFrames` 25/35 ✓).

### Findings

* **B1 (blocker): §7.5 and §7.9 read the October measurement the other way from its source.** `WIRE.md` §Proposed, verbatim:
  "with the send window it was ×0.320–0.900, better in 25 of 28 cells, at a fill +45 ms (strict +54) at 103 Mbit/s / 92 ms
  FIFO 20 and +14 ms at 103/46 CoDel, both at 50 %; **the window alone gave the same asks, so the gain is the window's**."
  The page's quote stops before that clause. The protocol's arm "3 with `--send-window-follows-cwnd`" was there to separate
  the two, and it did: the queue (candidate 1, one kind's server half) added nothing to asks over the window, and cost the
  fill +45 ms and +14 ms (and +31 ms in the rerun). §7.5 then argues "Ranked streams now do what the send window did there",
  and §7.9 tells the owner the October result "was a tie for jumps until the server also stopped writing far ahead, which
  today's ranked streams now do by themselves". Today's release *already has* ranked streams; so by the same analogy (T)
  the source predicts one kind ties today's release on jumps and may cost the fill, not that it gains. The owner is asked
  to decide a wire change on that paragraph. Fix: quote the clause; say in §7.5 and §7.9 that the nearest measurement
  credits the jump gain to the window (now ranked streams, already in the release) and charges the queue a fill cost, so
  one kind's case is the code and the bug class, with the jump a tie to be checked and the fill cost a cell.
* **B2 (blocker): the totals do not follow from their parts.** §7.4: downloader −78 +16, session −51 +15 (net −36); §7.3:
  ranking −14 +6, the lab flag ~−14, the planner about even. Summed (D): **−157 +37, net about −120** (±15 %: −100 to −140), or
  client alone −129 +31, net −98. The page says "product code about −95, +35, so −60 to −80 net", and §7.8 and §7.9 (the
  owner's paragraph: "about 60 to 80 lines ... about what the every-frame-a-request idea deletes") build on it. Like for
  like the comparison with 6b also changes: 6b's ~95/~15 is the downloader alone, against one kind's downloader −78 +16;
  across client and server one kind removes more than 6b's figure, not "about as much". Fix: re-sum, state what each total
  covers, and re-word §7.8 and §7.9.
* **m1: two session capabilities go with the 51 lines and are not named in "Loses" or §7.7.** `armWaiter`'s timer
  (`frame-session.ts:129-145`, `FRAME_TIMEOUT_MS` 15 000, "late when the session goes quiet") and its refusal of a second ask
  for the same frame (`:131`). With `survival: false` (`consumer.js:34`, a documented config) `watch()` and `lost()` are off
  (`downloader.js:598`, `:608`) and the timer is the only thing that turns a silent ask into `fail(index, …)` (`:506`); a fill has
  no per-frame timer ("no waiter and no timer per frame", `frame-session.ts` `fillFrames`' doc). Under one kind every ask is a
  run, so with survival off an ask on a dead path would wait forever (T). Two tests use it (`downloader.test.mjs:51`, `:79`).
* **m2: "goodput timed on a run's first to last frame (now on every run of two or more)" changes meaning.** `fillHandlers`
  (`downloader.js:555-579`) times bytes of its own frames from its first to its `to`. Today a run a jump ends never reaches `to`,
  so it gives no sample; under one kind it resumes behind the jump and does reach `to`, its interval holding the jump's
  frames but not their bytes: a sample biased low, which `serveKeep`'s cap (`:356`, goodput × `keepMs`) reads (T).
* **m3: the brief asks "lines and branches removed (counted)"; branches are not counted.** By hand on `7c5d22c4a` (D,
  ±3): about 19 conditionals go from the downloader (`ask` 4, `requestOnce` 1, `waitedOn` 2, `forgetEnded` 2, `serveWant`'s
  ended and owed tests 5, `landed` 1, the `runs === issued` guards 2, the `asksInFlight` gates 2), against about 3 in
  (the rank counter, the next run of `C` before the last runs dry, the keep run's rank).
* **m4: the planner half of one kind is already in the fixture tree as a lab flag.** `--fill-resumes-after-asks`
  (`planner.rs:57/:70-73/:97`, `lab_levers.rs:37/:70/:100`) is candidate 1: an ask no longer ends a fill and is served before
  its remainder. §7.3 names it only as deleted; §7.5 says "candidate 1 on ranked streams has not been measured" without
  saying its server arm needs no build, which makes §7.7's measurement cheaper to start (a release arm with the flag on,
  the downloader re-asking the remainder as today) (T).
* **n1:** `WIRE.md` §Proposed's cost "After each ask the fill's reader starts its read-ahead again; that cost is not measured"
  applies to every outranked run that resumes; §7.3 (*Readers*) could carry it as a cell.
* **n2:** quinn's priority is one `i32`; a rank that grows with every jump and an order within the run need a stated
  packing (rank × the series' frame count, say) and its bound (T).

**Fixtures and limits.** One tree, `claude/release-v0` `7c5d22c4a`, read with `git worktree`; the page at `d2ab3f1de`. Counts by
hand from function ranges, non-blank lines, ±15 % as the page's; branch counts ±3. Nothing built, run, timed or measured:
no relay, browser, server, phone or lab host.

**For the owner, in plain words**: the idea checks out against the code: the messages, the server's planner and the
browser's downloader would work as the page describes, and it does remove the bookkeeping where this week's "frame did
not decode" lived. Two things in its summary for you are wrong. First, it deletes more code than it says, about 120
lines across browser and server rather than 60 to 80, because its total was not the sum of its own parts. Second, the
October test it leans on says the opposite of how it reads it: in October, jumps got faster because of a send limit
on the server, not because of keeping the old batch running; keeping it added nothing to jumps and cost the batch
45 ms in one cell. Today's release already has the equivalent of that send limit, so the honest expectation is "jumps
about the same, fewer lines, one less class of bug, the batch's time to be checked", not "jumps faster". A fix row
corrects both paragraphs; the decision stays yours and still needs the one measurement.
