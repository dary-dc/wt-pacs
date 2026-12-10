state: done
started: 2026-12-10 17:07 UTC
heartbeat: 2026-12-10 17:09 UTC
by: wGYWtvWH
outputs: this file; MODES-ONE-WINDOW-FIX and MODES-ONE-WINDOW-FIX-REVIEW appended to docs/queue-client-2026-12-09.md; the client line's entry on claude/modes-one-window 12d118c70
## Resume
2026-12-10 17:07 UTC: claimed (docs/queue-2026-12-09.md: H3-HOST-RUN-FIX claimed by another worker at 17:00, HOST-OUTAGE and EGRESS-REPLACE-REVIEW running, the rest waiting on their needs; docs/queue-client-2026-12-09.md: MODES-ONE-WINDOW done 16:46 by iQbFugXe, its branch unmoved since 16:46). Next: read claude/modes-one-window ccaf65e1a (ask-model.md §13) blind against its sources.
2026-12-10 17:08 UTC: §13.1-§13.3 read against `lab/window-v0/jump-1202-summary.txt`, `claude/modes-one:docs/client/evidence/one-mode.md`, `claude/host-ask-queue:docs/transport/evidence/host-ask-queue.md`, RELEASE-ASKS-FIRST(-FIX), WIRE.md row 249; numbers hold but two blockers forming (§13.1's `dbts_c1-q8-g8-cut` claim contradicted by §12.14; O3's cell set). Next: the deletion list against `71a3c6d7e` (a subagent), then findings and the fix rows.
2026-12-10 17:09 UTC: done. Findings below; two blockers, their fix loop appended. Nothing to resume.
## Findings

Read blind against `claude/modes-one-window` `ccaf65e1a` (`docs/client/evidence/ask-model.md` §13, `docs/lines/client.md`). Sources re-read:
`claude/release-v0:lab/window-v0/jump-1202-summary.txt` (§12.14's summary), `claude/modes-one:docs/client/evidence/one-mode.md` and
`docs/design/modes.md`, `claude/host-ask-queue:docs/transport/evidence/host-ask-queue.md`, `docs/queue/RELEASE-ASKS-FIRST.md` and `-FIX.md`,
`claude/release-v0:docs/WIRE.md` §Proposed: one queue; the code at `claude/release-v0` `71a3c6d7e` (a subagent grepped the tree for both
switches; its omissions spot-checked by hand).

**Reproduced.** Every ratio in §13.2's table equals its source: J1 V ×3.508 LTE, ×4.591 LOSS, ×0.889 CLEAN, `dbts_c1` ×1.574, ×2.144; F ×0.949,
×3.002, ×1.099; J3 V ×0.729, ×0.574, ×1.092, F ×0.821, ×1.585, ×0.724; J2 V ×1.061, ×1.413, ×0.921, F ×0.744, ×0.723, ×0.664; packets V
×1.005-1.944, F ×0.384-0.648; CLEAN's decode-part fill ×1.084-1.162; the scroll ×1.130-1.187; one-mode.md's `g1`/`g8` reading cells, cine, X
(V ×1.08 LTE, ×3.75 CLEAN, LOSS ×1.38 unresolved; F a tie) and packets. §13.3: ranked streams' relay jumps (×0.57/×0.49, ×0.15/×0.26,
×0.98/×0.90), the fill +6-12 % behind DEEP18/DEEP103 (A ×1.057-1.071, A6 to ×1.120), form N's −34.9 %, −43.7 %, fills ≤ +2.7 %, W's −7.8 %,
−29.0 %, row 249's ×0.988-1.267 and ×0.320-0.900. §13.5's keep-ahead ~95 / ~260 lines (`docs/design/modes.md`); claim 8 (no `fillMode` in
`client/transport` or `server/`; the keep part ends in `issueFill` → `fillFrames`) and the level-series refusal (`viewer.js` `delivered`) hold.

**B1 (blocker: the headline misstates a measured series).** §13.1: "for every series that fits its memory window (`dbts_a1`, both clips,
`dbts_c1-q8-g8-cut`) P already does, V runs P's path there (§12.13)". §12.13 names only `dbts_a1` and the clips as running today's path, and
§12.14 timed V's keep part on `dbts_c1-q8-g8-cut`: "the frame jumped to is read from the cache by V and asked of the wire by P", J1 ×1.57 LTE,
×2.14 LOSS, J2 ×1.89 LTE, ×1.08 LOSS. The page tells the owner V is P where the series is held, on the one series where the rows show V slower
when it is held. §13.2 carries the same gap: its J2 row gives `dbts_b1` only (×1.06 LTE unflagged, though the summary calls it WORSE past ±5.4 %)
and drops `dbts_c1`'s ×1.89; the read-across names "the later jump on LOSS" only. The answer ("no") stands; what V costs where it holds the
series does not, and §13.4's "the fill as a setting" leans on it.

**B2 (blocker: two owed rows cannot decide what they say).** O1's rule asks V no worse than the better of P and F "on every cell", X
included, while §13.5 lists the keep part's pause on the exact press as *to build* and one-mode.md measured X ×3.75 on CLEAN for want of it:
run as written, O1 answers "no" by construction. O1 also compares V with F on J cells whose clocks §13.2 itself says differ ("F's clock in
§12.14 starts at frame 0 shown, P's and V's at the decode part's fill"); the rule does not align them. O3 would let `?fill=0` go as a switch on a
tie "on the cells F won", but lists four (`g1` LOSS R, T, B; `g1` CLEAN B) of the cells where F beat P in §13.2: `g8` R on LTE (−1 006 ms) and
CLEAN, J2 on all three forms (×0.66-0.74), J3 on LTE and CLEAN, CLEAN's first picture are left out, so a pass licenses a removal on cells it
never ran.

**m1 (the deletion list, §13.5).** Missed, each a place that names a switch at `71a3c6d7e`: `client/transport/downloader.test.mjs`'s keep-ahead
block (11 `keepAhead` uses, `keepAheadWorld`); `client/viewer/crafted.mjs` 143, 147 (the "window v0 needs the fill" refusal rows the gate runs,
`scripts/gate.sh` 163) and 81; `check.mjs`'s own `--fill`/`--window` flags; `lab/viewer/levers.js`, `levers.test.mjs` (gate 245), `hooks.js`,
`check-page.js` (`onDemand: q.get("fill") === "0"`); the report's `fill` and `window` fields (`viewer.js` 204-205) and the lab summaries that read
them (`lab/proposals/p2_summary.py`, `r2_summary.py`); docs `README.md` (3 places), `docs/design/client.md` §Window v0, `docs/ARCHITECTURE.md`'s
worker `start {…, fillMode, keepAhead, …}` (outside §An open page follows a server restart), `docs/design/api-v0.md`'s `startOf` keys. Counts:
21 code lines name `fillMode` (not 19; about 6 go outright, not ~8), and the wantFrom tests are 3, not 4. The `decodeFirst` key stays, rightly.

**m2 (smaller readings).** §13.2's first picture "tie, every cell" for V: CLEAN J3 is ×0.93 BETTER. F's `g8` T on CLEAN, ×1.23 worse, and V's
LOSS scroll back, ×1.09 worse, are left out of their rows. §13.1's "F … better … on later jumps (M)" drops §13.2's own clock caveat.

**n1.** O0 asks the owner whether data counts against F; the row's own metric list already names data used. Asking how it weighs (a product
setting for metered links, or a lab one) is fair; the fix need not change it.

## Result

1. **Every number in §13.2 and §13.3 reproduced** from its source (the 12-02 summary, one-mode.md, host-ask-queue.md, RELEASE-ASKS-FIRST and its fix,
   WIRE.md); the code claims (no server change, the level-series refusal) hold at `71a3c6d7e`. The answer, **no**, stands.
2. **B1**: §13.1 says V runs P's path on `dbts_c1-q8-g8-cut`; §12.14 timed V's keep part there, ×1.57-2.14 on J1 and ×1.89 on J2 LTE, the series
   held. §13.2's J2 row omits it and leaves LTE's ×1.06 unflagged.
3. **B2**: O1 fails by construction on X (the pause is unbuilt) and compares F on another clock; O3 tests four of F's wins and would license
   removing the switch on the rest.
4. **m1**: the deletion list misses the keep-ahead downloader tests, the gate's crafted-link refusals, four lab viewer files, the report fields
   and four docs; two counts high. **m2**: four readings. Fix loop appended (docs only): MODES-ONE-WINDOW-FIX, -FIX-REVIEW.
5. **Fixtures and limits** (the cited runs', unchanged): `dbts_b1` q8 g1/g8 and exact, `dbts_c1-q8-g8-cut`, `usb_cine_long-q8-g8` (lossy-sourced),
   `uscine_crc1-q8-g8`; one 4-vCPU cloud container, software decode, headless Chromium, a userspace relay (CLEAN decode-bound); the lab host's
   form N, one runner. This review ran nothing.

**For the owner, in plain words**: I re-checked the page that answers "can one download-ahead window replace both fill and on demand?". Its
numbers are all copied correctly and its answer, no, is right. Two things need fixing before you lean on it. First, it says that on series small
enough to fit in memory the window behaves exactly like today's default; but one of the measured volumes was such a series, and there the window
made a far jump 1.6 to 2.1 times slower, because it read the frame back from its cache. Second, two of the follow-up measurements it proposes
cannot give a fair answer as written: one would fail the window for a pause that has not been built yet and compares on mismatched clocks, and
the other would let the on-demand switch go after testing only four of the places where on demand was better. The list of what would be deleted
also misses about a dozen places. A fix row corrects the page; nothing is built or run.
