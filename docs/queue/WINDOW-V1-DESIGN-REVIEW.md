state: done
started: 2026-12-03 04:49 UTC
heartbeat: 2026-12-03 04:51 UTC
by: sWuzuZWE
outputs: claude/window-v1 198c84175 (ask-model.md §13.10 Review; docs/lines/client.md); WINDOW-V1-DESIGN-FIX and -FIX-REVIEW appended

## Resume

Done. Nothing left. WINDOW-V1-DESIGN-FIX takes §13.10's B1 and B2, then its other items.

## Result

* **Verdict: two blockers** (theory, no run; code read at claude/eval-release 759e4a11a, not seen in a browser).
* **B1.** Rule 4 and O1's recommended "(a), the current frame only" drop the slices a fast reader passes. The same file's
  §3.4 quotes IHE (S1) "The Image Display shall not skip slices during manual or automatic scrolling" and rules that
  policy "not admissible for DBT"; §4's rule says "none passed over (S1)". §13 says neither, and O1 lacks S1's own
  option: the display shows every slice and the reader is held at its pace.
* **B2.** Three predictions against the wrong baseline: today's window is centred (nearestGroups, ~7 of W 15 behind),
  so step 5 is a re-split, not a new tail; §13.5's "J much earlier" contradicts COMMIT §6 (a tie on J1); guard B
  regresses by design unless its tolerance is written as G·T.
* Rules struck: 1, 2, 4, 6 needed; 3 needed for jumps; 5 only once keep-ahead is the default; **7 adds nothing** (fold into O3).
* States: five cells use today's behaviour or an owner choice, not rules 1-6. Step 1 ships alone (the shown event
  already carries the painted frame). O2, O3 fair; O4 omits its cost; O5 is unreadable from §13.
* Also: the exact frame's own session cannot be stream-ranked (rank 0); the WebSocket client is not covered; §13.6's open
  check answered: several series of one host have separate cache keys (series-root.sh's per-id wt_url).
* Fixtures and limits: none opened; §13.8's (dbts_b1, dbts_c1 rows on one cloud container, one phone on home Wi-Fi). Gate not run: docs only, no merge.

*For the owner:* the proposal mostly holds: each rule but one is needed, and its first step (the status line naming
the slice actually shown) is small and stands alone. Two things must be fixed before you weigh it. First, it lets the
viewer skip slices you scroll past faster than they can be ready, and recommends that, while an earlier section of the
same document, quoting the breast-imaging display standard, ruled skipping out for tomosynthesis; the option that
standard itself describes (show every slice, and let the scroll go only as fast as the display) is missing from your
choice. Second, three of its predictions compare against the wrong "today": the current window already keeps slices
behind you, a far jump is predicted much faster though our own study predicts a tie, and the bytes guard would fail
by design. Both are wording and reasoning fixes; no new measurement is needed.
