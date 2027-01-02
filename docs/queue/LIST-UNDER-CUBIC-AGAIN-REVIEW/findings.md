# LIST-UNDER-CUBIC-AGAIN-REVIEW: findings (2027-01-02)

Blind review (this session wrote none of the work) of `claude/list-under-cubic-again` `a146d256c1`, draft PR 1115 into
`claude/ordered-list-only-trial` (`382e57a91e`, contained), page `docs/transport/evidence/lists-only-under-cubic.md`.
**Verdict: holds.** No blocker. Not merged (the row's rule).

## Checks redone

* **Page before the first counted row.** GitHub's push log for the branch: protocol, theory and predictions (`478049f902`)
  pushed 12:02:45 UTC; the pilot's read and n = 6 (`6d8a557a68`) pushed 13:05:25; the first counted visit starts 13:05:26
  (`t` of round 0's first row). `git diff 478049f902..HEAD` and `6d8a557a68..HEAD` on the page remove no line: §1–§4 were
  only added to (the pinned-pilot note, the n decision), both before round 0. The pilot started beside the protocol's
  writing and is uncounted, as the page says.
* **Rows are what the page says.** 240 rows, rounds 0–5 with 40 each; 60 of T (`today`, `--congestion cubic-restart
  --initial-window-bytes 240000`) and 60 each of L2, L4, L6 (`list`, the same and `--send-window-bytes` 2097152, 4194304,
  6291456). VOID: c725 3/120, c55 3/120; T 5, L6 1 (c725 T 2, L6 1; c55 T 3): as §5.
* **Recomputed.** `against_today.py` on `under-cubic.jsonl` and `--visits` on `under-cubic-pilot.jsonl`, and `ahead.py`,
  reproduce `under-cubic.txt`, `under-cubic-pilot.txt` and `under-cubic-ahead.txt` byte for byte. An independent script
  (not the reader) pairing FLICK's stop by round: c725 L2 − T −348 [−354, −343], L4 − T −173 [−177, −170], L6 − T 0
  [−5, +3] (n 5); c55 −343, −170, 0 (n 6): the page's medians and classes. `path`: L2 RTT 148–165 ms, cwnd 2.1–4.0 MB;
  L4 276–331, 6.4–10.2; L6 277–497, 9.8–10.5; no loss in any L visit: as §5 (rounding).
* **Theory checked by hand.** (1.5 F + W) ÷ R − a with F 2.15 MB, R 12.875 MB/s, a 25 ms: 0.39, 0.55, 0.71 s; today
  4.5 F ÷ R = 0.75 s. Matches §2 and §4.
* **Claims inside the fixtures.** The verdict's scope names both links, the relay (no `tc netem`: the page quotes the
  kernel's answer), `cubic-restart` only, the frame sizes, 6 rounds, one container, no phone. c55 RETURN's L − T (T 2 of 6
  VOID) is not claimed, per the page's own rule.
* **No arm below its best.** T runs the release tree with the deployed initial window, as in the trial; every arm has the
  same flags but W. The rig's change is the arms and `CONGESTION` only (diff read), and node now pinned off the relay's
  core; the unpinned pilot is kept apart and counted nowhere.
* **Repo checks** (the row's gate stopped at its prerequisites, see m2): `check_links.py` 3 unresolved, the same 3 as on
  `claude/ordered-list-only-trial`; `comment_budget.sh` ok; the `.mjs`, `.sh` and `ahead.py` parse; `docs/lines/transport.md`
  12 288 bytes (at the limit, within it); the line doc's one removed entry names PRs 779 and 781, both merged.
* **A new figure reaches the old choices.** `docs/app`, `docs/native`, `docs/client` hold no figure of the list's W arms
  (grep for the send window and the evidence file): nothing to correct.

## Findings

* **M1 (no blocker): the finding has no action.** The page ends "the next measurement of W should include Cubic on these
  links", and the Result says nothing of it: a "noted" (the standing rule: an action the same day, or why none). LIST-W-ARMS,
  which chooses how W is set, is started and its brief names no Cubic cell; changing a running row's protocol is not a
  review's to do. **Action taken here:** a note on LIST-DECISION-PAGE's brief (not started) that it carries this page's
  figures for every W option and labels each option's Cubic figure measured (2, 4, 6 MiB, this page) or theory (a W set from
  the handshake's round trip: W ÷ R ahead, derived). No measuring row appended: which W is chosen is the owner's, and a Cubic
  run of the chosen rule is owed only if it is neither 2 MiB nor a rule whose W on c725 and c55 is at most 2 MiB.
* **m1:** §5 `path`: "T lost 75–110 packets in 22 of 28 visits at c725" — the non-VOID rows give **75–121** (FLICK round 3
  121, BURST round 4 120); 22 of 28 is right.
* **m2:** the Result does not say the gate did not run: `gate.log` stops at the prerequisites (the WASM client not built in
  that container) and PR 1115 has no check runs (it targets `claude/ordered-list-only-trial`). The checks above were run by
  hand; the Result should say so.
* **m3:** prediction 5 "held" quotes L6's round trip "up to 497 ms"; its low end, 277 ms, is every c725 SMALL visit, where
  §2 says W does not bind. Consistent with the theory, but the page should say the range's low end is SMALL.
* **m4:** the n decision was pushed one second before the first counted visit began (13:05:25 against 13:05:26): it passes;
  a later protocol should push, then start.

m1–m4 are wording or a figure: minors, for the row that gathers them, no fix row.
