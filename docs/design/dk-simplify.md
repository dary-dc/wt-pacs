# What one want order makes redundant: options, counted

DK-SIMPLIFY, 2026-12-11 (`claude/work-ledger:docs/queue-client-2026-12-09.md`). The owner, 12-11: the data usage presets were expected to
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
| 5 | the aliases `?fill=0`, `?window=v0` | `presets.js:15-16,20-21`, `viewer.js:442` | ~4 / 0 in the product; about 15 lines in 9 scripts and checks move to `?preset=` | the same checks on `?preset=`; `presets.test.mjs` loses its 5 alias lines | low; saved rows keep the old query strings (`lab/proposals/p2_summary.py`, `r2_summary.py` key on `&fill=0`) | 4, as terms-dk's step 5 |
| 6a | the keep part as asks, not runs | `downloader.js:351-363` `serveKeep` | ~2 / ~3 | — | **ruled out by theory** (§4) | — |
| 6b | **one request kind in the downloader**: every frame an ask, held at a depth that follows the link | runs: `addToFill`, `nextRun`, `fillHandlers`, `issueFill`, the run branch of `serveWant`, the ended-run bookkeeping (`ended`, `forgetEnded`, `waitedOn`), the opening run in `connect`, `wanted` | ~95 / ~15 | G1's measurement (§4), with the jump cells and the first picture, rule first; `downloader.test.mjs`'s 137 checks (35 lines name runs, re-aimed); `client/contract`; the decode-failure intervention (`lab/decode-fail-ranked/run.sh`) | medium-high | 5, after RANKED-ADOPT and DECODE-FAIL-RANKED-FIX |
| 6c | the wire without `stream_frames` | server `planner.rs` (`Fill`, `fill_step`, `fill_range`, `fill_resumes`), `read_path.rs` `FillReader` (~190 with its docs), `Next::Fill`, the opening ask's `fill:A-B`; `fod` `StreamFrames`; the TS session's `fillFrames`/`armFill`; the WASM and native clients; 20 directories use it (D, `git grep`) | ~350 / ~10 (N: not counted closely) | every client and lab harness moved first | high; **a wire change, the owner's** | not now |

Candidates 1 to 5 together: about −14 product lines and +2 (D), one possible gain in speed (1, T) and one defect closed
(2). Candidate 6b is the one that removes a mechanism: about −80 net (D).

## 3 · What reading the code found on the way

* **A partial last group never asked (2).** `decodedCount` keeps at most `max(2, floor(d / g))` groups, with `d` the
  memory window. Where the window holds the series but not that many whole groups, `budget ∈ [n, g·⌈n/g⌉)`, the last
  partial group is neither decoded nor kept at frame 0: `#keepAhead` is off (`budget < n` false), so the want stops at
  the decode part. Run on the release's own functions (D): n 50, g 8, budget 50 → frames 48, 49 not wanted; n 25, g 8,
  budget 27 → frame 24 not wanted; budget 56 or g 1 → none missing. No fixture reaches it (`dbts_b1-q8-g8`'s window is
  16 of 50; `usb_cine`'s 1 024 at 512² 8-bit against 64 and 515 frames, `usb_cine_rgb`'s 341 against 64, D from
  `memoryWindow`), so it is a latent edge, not a seen failure. Candidate 2
  closes it and removes the clause that hid it.
* **A pointer that resolves nowhere.** `presets.js:1`, `controller.js:88` and the glossary's *data usage preset* cite
  `ask-model.md` §14 (and §14.2); on `claude/release-v0` that file ends at §12.15. §13 and §14 are on
  `claude/view-dk-design` (and `claude/modes-one-window`), never merged (D). For the coordinator: bring them in or repoint.
* **Branches only one preset reaches.** On demand: candidate 4's. Read-ahead and whole series: candidate 1's, and the
  keep part itself (`serveKeep`, `keptAhead`, `keepAhead`, `unkeep`, `unkept`, `keepStopped`, `refetched`/`uncached`, the
  `"keep"` priority in `fail` and `isQuiet`, ~45 lines, D), which is the capability, not a leftover; and the refusal of a
  keep part under a level series (`viewer.js:308`), a limit, not a branch to remove. Window: none of its own. The view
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
(after RANKED-ADOPT, which changes how asks and runs share the link).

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
