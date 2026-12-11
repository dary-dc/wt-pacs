# What one want order makes redundant: options, counted

DK-SIMPLIFY, 2026-12-11 (`claude/work-ledger:docs/queue-client-2026-12-09.md`); §7, one request kind that is a run, and the corrections dated in place, DK-ONE-KIND the same day. The owner, 12-11: the data usage presets were expected to
simplify the implementation. **Nothing is changed here**: each candidate is counted, with what would prove no capability
lost, its risk and its place in the order; the owner picks. Names as `claude/terms-dk:docs/design/terms-dk.md` (TERMS-DK, not merged) proposes them (*keep
part*, *run* for the server's push in index order, *preset*).

**Fixture and limits.** One tree, `claude/release-v0` at `7c5d22c4a`. Labels: (D) derived from the code or `git`, (T)
theory, (M) measured and cited, (N) not measured. Line counts are non-blank lines of the named functions or clauses,
counted by hand from that tree, ±15 % on the larger ones; nothing was built, run or timed but one derivation that calls
the release's own `wantOrder` and `decodedCount` (§3, candidate 2).

## 1 · Why the presets grew the client

VIEW-DK's merge `a3ba3ac78` changed product client code +129 −83 (D, `git diff --numstat`, tests and checks aside):
`presets.js` +41 and `index.html` +6 are the *Data usage* setting, a capability the release lacked; `viewer.js` +26 −19;
`controller.js` +44 −49, where one order (`wantOrder`) replaced two (`wantFrom`, `windowOrder`). So the controller did
shrink, by 5 lines; the growth is the setting. What did not go is what the presets left in place on purpose: the
aliases, on demand's own branches, the keep part's opening, and the two request kinds below the want.

## 2 · The candidates, one table

| # | candidate | where (D) | lines out / in (D) | what proves no capability lost | risk | order |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | the keep part's opening branch: under *read-ahead* and *whole series* the page dials with no want | `controller.js:48` `openingWant` (`if (keepMs > 0) return undefined`) | 1 / 0 | the trace (`lab/view-dk/trace.mjs`, `presets.test.mjs`): read-ahead's opening want equals window's decode part, later wants unchanged; the page's boot stamps, interleaved against the parent (the owner's rule for opening code); first picture under read-ahead against window on the relay | low | 1 |
| 2 | the keep condition said once: `decodedCount` takes the whole order when `d` reaches it, and `#keepAhead`'s `budget < n` goes | `controller.js:38-44`, `:130` | 1 / 1 | a controller test of the edge in §3 that fails today, mutated; the trace unchanged on every fixture | low | 2 |
| 3 | `cfg.keepMs > 0` in `setWant` | `downloader.js:346` | 1 clause / 0 | the downloader's keep checks (`downloader.test.mjs` from line 1319); at `keepMs` 0 `serveKeep`'s slice is already empty (`goodput && floor(goodput × 0 / b̄)` = 0) | low | 2, with it |
| 4 | on demand's own branches (`#oneFrame`): `#have`'s count of wholes, the `fillMs` guard, the page's `show(0)` on open, the status line's *on demand*, the lab's end condition | `controller.js:85,128,159,307`; `viewer.js:112,431`; `lab/viewer/hooks.js:67` | ~7 / ~1 | `client/viewer/check.mjs:572`, `series-check.mjs:141-142` and `demo-check.mjs`'s on-demand pass (they open `?fill=0` and read the status line); the trace for the opening want `[0]`; boot stamps (it moves `show(0)`, opening code) | low; it **changes the status line** (owner-visible) | 3 |
| 5 | the aliases `?fill=0`, `?window=v0` | `presets.js:15-16,20-21`, `viewer.js:442` | ~4 / 0 in the product; about 15 lines in 9 scripts and checks move to `?preset=` (*corrected 2026-12-11 after DK-SIMPLIFY-REVIEW m3: ~24 lines in 14 scripts and checks, plus 39 files under `docs/` naming `fill=0` or `window=v0`; 21 files outside `docs/` name one, saved rows included, D, `git grep` on `7c5d22c4a`*) | the same checks on `?preset=`; `presets.test.mjs` loses its 5 alias lines | low; saved rows keep the old query strings (`lab/proposals/p2_summary.py`, `r2_summary.py` key on `&fill=0`) | 4, as terms-dk's step 5 |
| 6a | the keep part as asks, not runs | `downloader.js:351-363` `serveKeep` | ~2 / ~3 | — | **ruled out by theory** (§4) | — |
| 6b | **one request kind in the downloader**: every frame an ask, held at a depth that follows the link | runs: `addToFill`, `nextRun`, `fillHandlers`, `issueFill`, the run branch of `serveWant`, the ended-run bookkeeping (`ended`, `forgetEnded`, `waitedOn`), the opening run in `connect`, `wanted` | ~95 / ~15 | G1's measurement (§4), with the jump cells and the first picture, rule first; `downloader.test.mjs`'s 137 checks (35 lines name runs, re-aimed); `client/contract`; the decode-failure intervention (`lab/decode-fail-ranked/run.sh`) | medium-high | 5, after RANKED-ADOPT and DECODE-FAIL-RANKED-FIX (*corrected 2026-12-11, DK-ONE-KIND after DK-SIMPLIFY-REVIEW m1: both are already in the fixture tree, `6bb646a06` and `a82f03101` ancestors of `7c5d22c4a`; 5, after G1's measurement, §7*) |
| 6c | the wire without `stream_frames` | server `planner.rs` (`Fill`, `fill_step`, `fill_range`, `fill_resumes`), `read_path.rs` `FillReader` (~190 with its docs), `Next::Fill`, the opening ask's `fill:A-B`; `fod` `StreamFrames`; the TS session's `fillFrames`/`armFill`; the WASM and native clients; 20 directories use it (D, `git grep`; *corrected 2026-12-11 after DK-SIMPLIFY-REVIEW n1: `stream_frames` alone in 16 directories outside `docs/`, 26 with it; with `fillFrames` and `StreamFrames`, 25 and 35*) | ~350 / ~10 (N: not counted closely) | every client and lab harness moved first | high; **a wire change, the owner's** | not now |

Candidates 1 to 5 together: about −14 product lines and +2 (D), one possible gain in speed (1, T) and one defect closed
(2). Candidate 6b is the one that removes a mechanism: about −80 net (D).

## 3 · What reading the code found on the way

* **A partial last group never asked (2).** `decodedCount` keeps at most `max(2, floor(d / g))` groups, with `d` the
  memory window. Where the window holds the series but not that many whole groups, `budget ∈ [n, g·⌈n/g⌉)` (*corrected
  2026-12-11 after DK-SIMPLIFY-REVIEW m2: too wide, the two-group floor covers some of it; exactly `b ≥ n` and
  `max(2, ⌊b/g⌋) < ⌈n/g⌉`, so n 9, g 8, b 9 misses nothing*), the last
  partial group is neither decoded nor kept at frame 0: `#keepAhead` is off (`budget < n` false), so the want stops at
  the decode part. Run on the release's own functions (D): n 50, g 8, budget 50 → frames 48, 49 not wanted; n 25, g 8,
  budget 27 → frame 24 not wanted; budget 56 or g 1 → none missing. No fixture reaches it (`dbts_b1-q8-g8`'s window is
  16 of 50; `usb_cine`'s 1 024 at 512² 8-bit against 64 and 515 frames, `usb_cine_rgb`'s 341 against 64, D from
  `memoryWindow`), so it is a latent edge, not a seen failure. Candidate 2
  closes it and removes the clause that hid it. *Added 2026-12-11 (m2): the edge is not the keep presets' alone; under
  window the want also stops at 48 of 50 at frame 0 while memory holds 50, so candidate 2 changes window's want there
  too; "the trace unchanged on every fixture" holds because no fixture reaches it.*
* **A pointer that resolves nowhere.** `presets.js:1`, `controller.js:88` and the glossary's *data usage preset* cite
  `ask-model.md` §14 (and §14.2); on `claude/release-v0` that file ends at §12.15. §13 and §14 are on
  `claude/view-dk-design` (and `claude/modes-one-window`), never merged (D). For the coordinator: bring them in or repoint.
* **Branches only one preset reaches.** On demand: candidate 4's. Read-ahead and whole series: candidate 1's, and the
  keep part itself (`serveKeep`, `keptAhead`, `keepAhead`, `unkeep`, `unkept`, `keepStopped`, `refetched`/`uncached`, the
  `"keep"` priority in `fail` and `isQuiet`, ~45 lines, D), which is the capability, not a leftover; and the refusal of a
  keep part under a level series (`viewer.js:308`), a limit, not a branch to remove. *Added 2026-12-11 (DK-SIMPLIFY-REVIEW m4): `decodedCount`'s `d === 1` (`controller.js:39`) is on demand's alone too; it
  defines the preset under groups (without it `d` 1, `g` 8 decodes two groups), so it stays.* Window: none of its own. The view
  worker passes two numbers and has none; the server knows no preset and has none.

## 4 · Two request kinds: what the run is for

Below the want there are two ways to put a frame on the wire: an **ask** (`request_frame`, one frame, `askDepth` = 4
of them at most in flight, `downloader.js:26`) and a **run** (`stream_frames`, a contiguous range written without
waiting for the client). The downloader sends a run when the want's head ascends `askDepth` frames or more and nothing
is owed, else asks; an ask during a run ends it on the server, and the remainder is issued again behind the ask
(`docs/WIRE.md` §An ask during a fill). The keep part goes out one group a run once the decode part owes nothing.

What the sources already say:

* `ask-model.md` §3.5: "They differ in one quantity, C. A run is the want's ascending head written without waiting for
  the client; an ask is the want's head when it is not the next index. The run's advantage is the server reading ahead
  and no request a frame; its price is that everything written is committed, and a turn or a jump then waits L. […]
  Under it a run and asks held at the saturating depth carry the same order, and whether the run is still needed is one
  owed measurement".
* `how-viewers-and-readers-ask.md` G1: "**The deciding measurement, and the cheapest here:** the same frames as
  `request_frame`s held at `D_min` against one `stream_frames` run, last frame and bytes, on the five total-time links,
  interleaved — a lab page and no server change." It has not been run (D: no row or page reports it).
* `adr/client-window-depth.md`: "Below `D_min` utilisation is `min(1, D·Tf / (RTT + Tf))`".

**6a, the keep part as asks, is ruled out by theory.** The run is what lets a jump overtake the keep part: the server
ends a run when an ask arrives, but serves asks in the order they came (`planner.rs` `next`, `in_hand.pop_front()`).
Keep asks in flight would put up to 4 kept frames ahead of the jump's frame, 4 × 0.464 MB = 1.86 MB for the
`dbts_b1-q8-g8` view (D, b̄ from `ask-model.md` §12.4), about 0.28 s at 53 Mbit/s and 0.83 s at 18 (D), on top of what
was already written. The keep part's cap also needs a goodput, today timed on runs only (`fillHandlers`).

*Corrected 2026-12-11 (DK-ONE-KIND, after DK-SIMPLIFY-REVIEW M1): "ruled out by theory" is withdrawn. 6a and 6b are
one question: 6b makes the keep part asks too, and deletes `issueFill`, which `serveKeep` and the goodput need. The
1.86 MB is an upper bound: a run's frames already sent on the path also precede a jump's frame (ranked streams reorder
only bytes not yet sent), so the cost is the ask depth's excess over what a run has in flight, about one frame at a
depth that follows the link (T). Both fold into G1's measurement. §7 takes the other way out: one kind that is a run,
ranked, so a jump overtakes kept frames the planner or quinn still holds.*

**6b, everything as asks, is plausible and unmeasured.** With a fixed depth of 4, utilisation is full only where four
frames cover the path's bandwidth-delay product: at 53 Mbit/s and 150 ms that is ~1 MB, so frames of ~250 KB or more
(D). The DBT view's 464 KB frames pass; smaller frames would leave the link idle (T). So 6b needs the depth to follow
the link (frames in flight ≈ goodput × RTT ÷ b̄, plus one), which is what `D_min` "stays the link's" already says. What
it would remove besides the run code: the ended-run bookkeeping (`ended`, `forgetEnded`, `waitedOn`), which exists
because a run ended by an ask can still be writing frames a decoder's chain waits on. That is where this week's decode
failure lived: "When a jump's ask then lands, `forgetEnded()` deleted the record of the frame still on the wire, and
`pump()` failed the later frame, already in hand" (`claude/work-ledger:docs/queue/DECODE-FAIL-RANKED.md` §Result item 1,
M: 5 of 30 visits before its fix, 0 of 30 after); and its review's blocker is in the same lines (DECODE-FAIL-RANKED-FIX's
brief: a frame `forgetEnded()` keeps is neither owed nor wanted after a resume). What it would lose: the opening run that rides the session URL
(`?ask=fill:A-B`, served behind the accept). `?ask=frame:N` carries one frame; the rest would follow a round trip later
(T), unless the URL ask takes a list, which is a wire change. And the server's sequential reader (`FillReader`) would
serve no product client; asks are read by the tile reader, which reads ahead the frames named behind the served one,
up to `slots − 1` (`docs/adr/disk-access.md` §1).

**What `stream_frames` then serves.** Under 6b, the native client, the lab's harnesses and any third client of the
seam (`docs/CLIENTS.md`); the server keeps it. Under 6c, nothing: it goes, with the `FillReader`.

**The rule for 6b, before any row** (the form `ask-model.md` §14.7 uses): asks at a depth from the link replace runs
only if no cell is worse than today's downloader beyond the larger of 30 ms, 5 % and the A/A spread, on the five relay
forms (CLEAN, LTE, LOSS, DEEP103, DEEP18), cells: the decode part's fill (last frame), the first picture, J1, J3 and a
read-ahead visit's bytes; every frame decoded and exact; the arms interleaved; on the wire the release carries then
(after RANKED-ADOPT, which changes how asks and runs share the link; *corrected 2026-12-11, m1: RANKED-ADOPT is in the
fixture tree already*).

## 5 · The order

1. Candidate 1, then 2 with 3, then 4, each a commit with its test mutated and the gate whole, client only, no wire
   change; 4 waits for the owner's word on the status line.
2. Candidate 5 after terms-dk's renames, as its step 5.
3. Candidate 6b only after G1's measurement passes its rule; 6c only after 6b ships and every client has moved, by the
   owner's word.

## 6 · For the owner

The presets did what was hoped in the part that decides *what* to fetch: one order around the reader replaced two, and
the controller got slightly smaller. The client grew because the *Data usage* setting is new, and because four small
things were kept to change no behaviour: the old link switches as aliases, a few lines that only on demand runs, a
branch that makes read-ahead open without the dial carrying its first frames, and a cap that, at one rare memory size,
leaves the last few frames of a series unasked (found here, reached by no fixture). Those come out for about a dozen
lines, cheaply and with tests that already exist. The bigger simplification sits one level down. The downloader has
two ways to ask the server for frames: one frame at a time, at most four in flight, or a *run* that tells the server
"send everything from here to there" and keeps the link full without asking again. A run fills the link whatever the
distance; four single asks fill it only when four frames are bigger than what the path holds in flight, which is true
for DBT's large frames and not for small ones. The price of runs is bookkeeping for a run cut short by a jump, and
that bookkeeping is exactly where this week's decode failure lived. Using only single asks, with the number in flight
following the link, would delete about 80 lines and that whole class of bug, but it changes what goes on the wire
between frames, so it waits for one measurement the project has owed since October: the same frames as asks against
one run, on every relay link, with the rule written first. The keep part as single asks, the other way to halve the
mechanisms, is worse in theory: a jump would queue behind kept frames instead of cutting them off.

## 7 · One request kind that is a run (DK-ONE-KIND)

DK-ONE-KIND, 2026-12-11. The owner: "one request for many frames beats one per frame; DK-SIMPLIFY's item 6 went the
other way, every frame an ask" (`claude/work-ledger:docs/queue-client-2026-12-09.md`, its row). **Theory; nothing
changed, built or run.** Same fixture tree as above (`7c5d22c4a`), same labels; counts by function range, ±15 %.

### 7.1 · The shape

One message, `{"op":"run","from":A,"count":N,"rank":R}` (T). The server holds the runs it has been sent and keeps
three rules:

1. **The highest rank first.** It serves the next frame of the highest-ranked run in hand; runs of one rank in the
   order they came.
2. **No message ends a run.** A run ends when its count is served, when it is refused, or with the session. A frame a
   higher run served is skipped by a lower one (the planner's `Fill.served` today, `planner.rs:44`).
3. **A frame's stream carries its run's rank.** quinn's priority is rank first, then the order within the run, so a
   higher run's frames go before a lower run's bytes not yet sent. (*corrected 2026-12-11 after DK-ONE-KIND-REVIEW n2: quinn's priority is one `i32`,
   so rank and order share it by a stated packing, e.g. rank × the series' frame count + the frame's place in its run,
   bounded by the jumps a session can make before the packing overflows; neither is chosen here, T*)

An **ask is a run of one** at a rank above the want's; a **jump is a new run ranked above every run in hand**: the
planner serves it next, and the run it overtook resumes behind it with no message from the client.

Because nothing ends a run, the client bounds what it commits by the **count**: the decode part goes out as runs of
`C` frames, the next sent before the last one runs dry, with `C·b̄` at least the path's bandwidth-delay product
(the role `askDepth` plays for asks, `adr/client-window-depth.md`'s `D_min`); the keep part as today, one group a run,
at the lowest rank. Every frame the client sent for then arrives, is refused, or goes with the session: what is owed
is exactly what was sent for and has not landed (T).

### 7.2 · What the wire keeps and loses

| | today (`docs/WIRE.md` §FoD messages) | one kind |
| --- | --- | --- |
| messages | `request_frame`, `stream_frames`, `end_stream` | `run`; the old three kept as mappings for the native client, the harnesses and third clients (`docs/CLIENTS.md`) until each moves |
| an ask during a run | "any message in hand ends the fill" (§An ask during a fill); the client sends the remainder again | the run is outranked, not ended; it resumes behind |
| order between messages | asks FIFO (`planner.rs:96`, `pop_front`); asks above fills, earlier asks above later ones (`link.rs`, `take_ask_priority`) | rank, then arrival; a later jump above an earlier one |
| the opening ask | `?ask=frame:N`, `?ask=fill:A-B` | the same two, read as a run of one and a run of `B−A+1` at the base rank: no URL change |
| refusals | per frame; a range outside the series refused whole at `from` | unchanged |
| a server ordering rule | none (`adr/reject-server-ordering.md`) | still none: the rank is the client's, as row 249's candidate 1 argued for its queue (`WIRE.md` §Proposed) |

**Loses**: the client's way to stop a run (`end_stream`, or any message), which today is how a jump discards the
rest of the old run. Under one kind the discard is bounded by `C` instead (§7.4).

### 7.3 · The server

* **Planner** (`planner.rs`, 136 non-blank code lines above its tests): `fill: Option<Fill>` becomes runs by rank; the
  end of the fill on any message (`:97-99`) goes; `fill_resumes` and its lab flag `--fill-resumes-after-asks` (in
  `main.rs`, `lab_levers.rs`, `server.rs`, ~14 lines) go, since resuming becomes the behaviour; `Next::Tiles` names the
  next frames the planner will serve, not the asks behind this one. About even in lines (N: not counted closely).
  (*corrected 2026-12-11 after DK-ONE-KIND-REVIEW m4: that flag is candidate 1, the planner half of one kind, already in the fixture tree:
  `planner.rs:57`, `:70-73`, `:97`, `lab_levers.rs:37`, `:70`, `:100`; with it on, an ask no longer ends a fill and is
  served before its remainder. So the server arm of §7.7's measurement needs no build: a release arm with the flag on,
  the downloader re-asking the remainder as today, T*)
* **Ranking** (`link.rs`): `fill_priority`, `take_priority`, `take_ask_priority` (~14 lines) become one priority from
  (rank, order) (~6). A jump's rank above every earlier one inverts today's "earlier asks above later ones" between
  jumps; within a jump, order is kept.
* **Readers**: a run longer than the tile reader's slots keeps the sequential reader (`FillReader`, the kernel told
  the next 4 MiB); a short one keeps the ring (`adr/disk-access.md` §1). Both stay; what changes is that the run's
  length, not the message's kind, picks. (*corrected 2026-12-11 after DK-ONE-KIND-REVIEW n1: `WIRE.md` §Proposed's cost, "After each ask the
  fill's reader starts its read-ahead again; that cost is not measured", applies to every outranked run that resumes:
  a cell of §7.7's measurement, T*)

### 7.4 · The downloader and the session

**Keeps**: the want order, the decode and keep parts, `wholeGroups`, the records, the cache, the decoders, the
survival path (owed = records on the wire), goodput timed on a run's first to last frame (now on every run of two or
more), and the opening run riding the dial. (*corrected 2026-12-11 after DK-ONE-KIND-REVIEW m2: the goodput sample changes meaning. `fillHandlers`
(`downloader.js:555-579`) times a run's own bytes from its first frame to its `to`; today a run a jump ends never reaches
`to` and gives no sample, while under one kind it resumes behind the jump and does, its interval holding the jump's
frames but not their bytes: a sample biased low, which `serveKeep`'s cap (`:356`, goodput × `keepMs`) reads. The sample
has to skip, or subtract, a run outranked while it ran, T*)

**Loses** (D, `downloader.js` on `7c5d22c4a`): `ask` (29 non-blank lines) with its hold-and-release on the envelope
head; `requestOnce` and `onWire` (11); `asksInFlight` and its gates (`:38`, `:352`, `:582`, `:621`); the ended-run
bookkeeping, `ended`, `forgetEnded`, `waitedOn` and their lines in `serveWant` and `landed` (~23); `runs` and the
`runs === issued` guards against a second fill ending the first (~6); `askFor`'s split between promotion and the wire
(12 → ~5). About **−78** lines. **In**: the rank counter, runs of `C` sent ahead of need, the one issuing path in
`serveWant` (~16). Net about **−60** (D).

In the TypeScript session (`frame-session.ts`): the per-frame waiters, `armWaiter`, `failWaiter`, `takeWaiter`, the
`onHead` plumbing and `requestFrame` (51), become a map from frame to its run's handlers grown from `armFill` (~12),
`requestFrame` kept as a three-line run of one for the lab and the contract suite: about **−36**.
(*corrected 2026-12-11 after DK-ONE-KIND-REVIEW m1: two capabilities go with those 51 lines and are named in neither "Loses" nor §7.7.
`armWaiter`'s timer (`frame-session.ts:129-145`, `FRAME_TIMEOUT_MS` 15 000, late when the session goes quiet) and its refusal
of a second ask for the same frame (`:131`). With `survival: false` (`consumer.js:34`, a documented config) `watch()` and
`lost()` are off (`downloader.js:598`, `:608`), and the timer is the only thing that turns a silent ask into
`fail(index, …)` (`:506`); a fill has no per-frame timer. Under one kind every ask is a run, so with survival off an ask on a
dead path would wait forever (T) unless a run carries a timer of its own. Two tests use it (`downloader.test.mjs:51`,
`:79`); §7.7 adds both.*)

(*corrected 2026-12-11 after DK-ONE-KIND-REVIEW m3: branches, which the brief asked counted, by hand on `7c5d22c4a` (D, ±3): about 19
conditionals go from the downloader (`ask` 4, `requestOnce` 1, `waitedOn` 2, `forgetEnded` 2, `serveWant`'s ended and owed
tests 5, `landed` 1, the `runs === issued` guards 2, the `asksInFlight` gates 2), against about 3 in (the rank counter, the
next run of `C` before the last runs dry, the keep run's rank).*)

Together, product code about **−95, +35**, so **−60 to −80 net** with the server's ±10 (D, ±15 %); 6b's was −95 +15.
(*corrected 2026-12-11 after DK-ONE-KIND-REVIEW B2: those totals are not the sum of their parts. Summed from §7.4 and §7.3 (D, ±15 %): downloader
−78 +16, session −51 +15, ranking −14 +6, the lab flag ~−14, the planner about even: **−157 +37, net about −120** (−100 to
−140) across client and server; the client alone **−129 +31, net about −98**. Like for like with 6b: 6b's ~95 / ~15 is the
downloader alone, against one kind's downloader −78 +16; across client and server one kind removes more than 6b's figure.*)

**What it removes that matters more than lines**: the class of bug DECODE-FAIL-RANKED found. `ended` exists because a
run ended by an ask may still be writing frames the client cannot name; with ranked streams an ask's landing no longer
proves the run's earlier frames landed, and that is where `forgetEnded()` dropped a record a decoder's chain waited on
(`claude/work-ledger:docs/queue/DECODE-FAIL-RANKED.md` §Result item 1, M: 5 of 30 visits failed before its fix, 0 of
30 after). Under one kind no run is ended, so nothing is owed that the client cannot name (T).

### 7.5 · A jump

| | today | one kind (T) |
| --- | --- | --- |
| what precedes the jump's frame | bytes already sent on the path; since 12-02 not quinn's unsent fill (ranked streams) | the same: a higher rank goes before every lower byte not yet sent |
| the old run | ended on the server; the client sends the remainder again on the asked frame's head, and the wire waits about a round trip less the asked frame's own time (row 229 gained up to 256 ms by moving it to the head, `WIRE.md` §Proposed) | resumes behind the jump with no message and no gap |
| bytes discarded | what the old run had sent past the jump (in flight) | its frames the want no longer holds, at most `C` a run in hand: bounded, like `askDepth` asks today, and not bounded by the path |
| 6a's objection (a jump behind kept asks) | — | gone: kept frames sit at the lowest rank, and the jump's run outranks them in the planner and in quinn |

The nearest measurement is row 249's candidate 1, the server keeping the fill and an ask moving to its front, on
the shared stream: "Candidate 1 alone moved the ask ×0.988–1.267 (a tie, or worse in four 10 % cells); with the send
window it was ×0.320–0.900, better in 25 of 28 cells, at a fill +45 ms (strict +54) at 103 Mbit/s / 92 ms FIFO 20 and
+14 ms at 103/46 CoDel" (`WIRE.md` §Proposed, M, 2026-10-16 and 10-22). Ranked streams now do what the send window
did there, keep unsent fill bytes behind the ask (T); candidate 1 on ranked streams has not been measured.

(*corrected 2026-12-11 after DK-ONE-KIND-REVIEW B1: the quote above stops before the clause that decides how it reads. `WIRE.md` §Proposed goes on,
verbatim: "both at 50 %; the window alone gave the same asks, so the gain is the window's. A rerun beside an ask stream
of its own kept the queue with the window as the candidate, its one fill cost +31 ms at 103/92 CoDel, the strict reading
undecided on that host." So the nearest measurement (M) credits the jump gain to the window, whose role ranked streams
now play and which the release already has, and charges the queue (candidate 1, one kind's server half) a fill cost:
+45 ms, +14 ms, and +31 ms in the rerun. By the same analogy (T) one kind ties today's release on jumps and may cost the
fill; it does not predict a faster jump. One kind's case is therefore the code and the bug class (§7.4); the jump is a
tie to be checked and the fill cost a cell, both in §7.7's measurement, whose server arm already exists as a lab flag
(§7.3, m4).*)

### 7.6 · Round trips and request bytes

Request bytes are not the difference (D): a `request_frame` for frame 48 is 37 B with its length, a `run` 46 B; the
`dbts_b1-q8-g8` view's 50 frames as asks are 1 850 B against 23.2 MB of frames (b̄ 0.464 MB, `ask-model.md` §12.4),
8·10⁻⁵. Nor are round trips, once the depth fills the link: neither shape idles after the first. The difference is
**who has to know the depth**. `D_min = ⌈0.95·(1 + RTT/Tf)⌉` frames (`adr/reject-server-ordering.md` §2), derived:

| link (Mbit/s, RTT ms) | `D_min`, 464 KB frames | `D_min`, 50 KB frames (T: no fixture) | BDP |
| --- | ---: | ---: | ---: |
| 18, 46 | 2 | 3 | 0.10 MB |
| 103, 46 | 3 | 13 | 0.59 MB |
| 53, 150 | 3 | 20 | 0.99 MB |
| 218, 10 | 2 | 7 | 0.27 MB |
| 18, 825 (LTE loaded p50, `wire.md` §3) | 5 | 37 | 1.86 MB |

Today's run needs no depth; today's four asks fill all but the last row for the DBT view (there 4·206/(825+206), 0.80
of the link, D) and few rows for small frames. Per-frame asks at a depth that follows the link (6b) send `D_min`
messages to keep `D_min` frames committed; one kind sends one message per `C` frames and commits the same. Both need
the client to know the bandwidth-delay product, which it does not measure today (goodput yes, round trip no; T).

### 7.7 · What proves no capability lost

* The planner's and the server's tests re-aimed: `a_data_request_during_a_fill_ends_it_and_is_served_next` becomes
  "a higher run is served next and the lower resumes"; `request_frame_during_fill_switches_to_on_demand` (`server.rs`)
  changes meaning and is rewritten, each mutated.
* `downloader.test.mjs`'s 137 checks, 33 of them naming a fill or run, re-aimed; `client/contract`; the native
  client and harnesses on the old messages unchanged.
* The decode-failure intervention (`lab/decode-fail-ranked/run.sh`): 0 failed of 30.
* (*corrected 2026-12-11 after DK-ONE-KIND-REVIEW m1.*) With `survival: false`, a run on a path gone silent fails its frames within
  `FRAME_TIMEOUT_MS`, as `armWaiter`'s timer does today (`downloader.test.mjs:51`, `:79` re-aimed), and a second ask for a
  frame already asked is refused as `:131` refuses it; each mutated.
* **The measurement, rule first** (the form of §4's): one kind replaces today's two only if no cell is worse than
  the release beyond the larger of 30 ms, 5 % and the A/A spread, on the five relay forms (CLEAN, LTE, LOSS, DEEP103,
  DEEP18); cells: the decode part's fill (last frame), the first picture, J1, J3, a read-ahead visit's bytes, **and the
  bytes discarded after a jump** (one kind's own cost); every frame decoded and exact; arms interleaved. G1 (asks
  against one run) and this are one session's arms: release, 6b, one kind, release again.

### 7.8 · Risk, and against 6b

Medium-high, and **a wire change, so the owner's**: a new message, a planner whose order is rank then arrival, and a
priority that inverts between jumps. 6b removes about as much and changes no message: everything rides
`request_frame`, which the server already serves. (*corrected 2026-12-11 after DK-ONE-KIND-REVIEW B2: not about as much. In the downloader alone
6b removes ~95 and one kind ~78 (+15 and +16); across client and server one kind removes about −157 +37, net about −120
(§7.4), more than 6b's figure, which counts the downloader only.*) One kind keeps what 6b gives up: the opening run on the dial, the
server's sequential reader for the product, one message for many frames, and a jump that never waits for a run to be
asked again. Which is better is the measurement's, not this page's. Order: after the owner's word on the wire, with
§5's step 3.

### 7.9 · For the owner

You are right that one request for many frames is the better unit, and it also removes the bug class the other
direction removed. Today a jump has to stop the running batch, and the browser then guesses which of that batch's
frames are still on their way; that guess is where this week's "frame did not decode" lived. If instead every
request is a batch with a priority number, and a single frame is just a batch of one, a jump becomes a new batch with
a higher number: the server sends it first, the old batch carries on behind it, nothing is stopped, so there is
nothing to guess. The cost is that the server can no longer be told to stop a batch, so the browser keeps each batch
short (a few frames, enough to keep the line busy) and sends the next before the last runs out. It would delete about
60 to 80 lines across the browser and the server, about what the every-frame-a-request idea deletes, but unlike that
idea it changes the messages on the wire, which is yours to decide, and like it, it needs one measurement first; the
closest one taken, in October on the old shared stream, was a tie for jumps until the server also stopped writing far
ahead, which today's ranked streams now do by themselves.

(*corrected 2026-12-11 after DK-ONE-KIND-REVIEW B1 and B2; the two claims above are wrong.*) It deletes more than that: about 120 lines across the
browser and the server (about 100 in the browser alone), more than the every-frame-a-request idea, whose ~95 counts the
browser's downloader only; the earlier total was not the sum of its own parts. And the October test says the opposite
of how the paragraph read it: jumps got faster there because of a send limit on the server, not because the old batch
kept running; keeping it added nothing to jumps and cost the batch 45 ms in one cell (14 and 31 ms in others). Today's
release already has the equivalent of that send limit (ranked streams), so the honest expectation is jumps about the
same, fewer lines, one class of bug gone, and the batch's time to be checked; not faster jumps. The server half can be
measured without building anything (a lab switch already does it). The decision is still yours, and still needs that
one measurement.
