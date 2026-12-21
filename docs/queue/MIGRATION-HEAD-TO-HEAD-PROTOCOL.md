state: done
started: 2026-12-21 17:44 UTC
heartbeat: 2026-12-21 17:49 UTC
by: eyZSZfwF
outputs: claude/migrating-client-design c982ea411, PR 587 (draft, not merged)

## Checked against CLAUDE.md §Measurement, point by point

The protocol: `docs/native/evidence/migrating-client.md` §5 on `claude/migrating-client-design` (PR 587), `bfb53fcb6`..`c982ea411`.

* **Interleave the variants**: every arm once per round, one arm per Wi-Fi off/on cycle, a fresh seeded permutation per round; the four conditions in seeded blocks of four (§5.4). Where both servers cannot be reached on their own ports, block interleaving (W S S W) and the verdict says so (H6).
* **Mutate every new test**: the protocol adds no test. The builds it waits for (B's held request at the pace, D's changes, any missing per-attempt bytes field) owe their tests and mutation by their own rows.
* **Page-cache eviction is not a test lever**: not used; no disk path is timed (frames served from each server as configured).
* **Quote latency or throughput, not both**: waits only (§5.5); a fill is timed to its last byte, never as a rate.
* **Say where the host saturates**: the phone (CLI 50 % of one core; Chrome's processes 80 %), the internet host (80 % of any core; the 53 Mbit/s ceiling); nothing claimed past either (§5.7).
* **Choose so none loses to its build**: survey, eliminations and a best-effort design per survivor were done by the design (§1–§2) and reviewed by advocates (MIGRATING-CLIENT-DESIGN-REVIEW); this session wrote none of them and pre-registers only. Each arm runs at its best or gives no verdict (§5.2: a dry run otherwise); stack differences are measured by intervention H4 and netted out; B's held request is checked by H1, its move by H2; each loser is re-checked once with the one change its rows point to (§5.7).
* **Name the fixtures and their limits**: §5.4 and §5.7 Scope: one S23, its Chrome, one carrier at one place, one host, `usb_cine` (lossy-sourced), nginx for B's door, a CLI for Q's part (no `onLosing`, no Doze); Android only.

Not run here: `scripts/gate.sh --quick --no-browser` stops at its prerequisites (missing `client/transport/wasm/pkg/transport_wasm_bg.wasm`; a worker does not build or install to change what the gate runs); docs only, `scripts/check_links.py` 3 unresolved, the base's 3.

## Resume

2026-12-21 17:48 UTC: §5 pushed (bfb53fcb6 and next); next: §Measurement check in status file, PR 587 body, done
2026-12-21 17:45 UTC: claimed 17:45; reading design (PR 587 393c9ba32), NM §5, NC §6, H3, AS; next: write §5 protocol in docs/native/evidence/migrating-client.md on claude/migrating-client-design
2026-12-21 17:44 UTC: claimed. Next: the brief.

## Result

Done: the head-to-head pre-registered as `docs/native/evidence/migrating-client.md` §5 on `claude/migrating-client-design` (PR 587), `bfb53fcb6`..`c982ea411`; documents only, the design unchanged, nothing run or built.
Arms, Android only: Q (the switch client, PR 585, standing for A and C's QUIC part, in the mode NM §5.3 chooses), B (the fetch arm against stock nginx with a request held open), D at its best (NC's three changes and the liveness check), D as it is (the anchor to the 2026-12-10 rows).
Fieldable today: Q, D as it is, B's fill state. Waits for builds: B's held request at the pace (one ranged GET read at the pace), D's changes; a run short of an arm's best is a dry run with no verdict on it.
Interventions first (H1–H6): B's held body not finished at each switch, B moved (nginx's line), every GET h3, the arms' no-switch waits within 0.05 s (else netted), one clock, both servers reachable.
Rounds: Wi-Fi lost and appears, pace and fill, mobile_data_always_on 1 and 0, 12 rounds a condition, every arm once per round in a seeded order (192 cycles). Measures: the reader's longest wait, bytes received twice, the first frame on the new network; waits only.
Rule: X leads Y when the paired median exceeds 0.15 s and is positive in 9 of 12; the choice is the arm no other leads in any cell, at a tie the least to build (D, B, Q); each loser re-checked once. Saturation: phone CLI 50 % of a core, Chrome 80 %, host 80 % of any core and its 53 Mbit/s ceiling.
Fixtures: one S23, its Chrome, one carrier at one place, one host, usb_cine (lossy-sourced), nginx for B's door, a CLI for Q's part; no iOS. CLAUDE.md §Measurement checked point by point in this file. Gate stops at its prerequisites here; check_links 3 unresolved (the base's).
In plain words: the final test that picks the client is now written before anything is built for it. On one Android phone, the app's network piece, the page fetching over HTTP/3 with a request always open, and the browser at its best take turns through the same network switches; whichever no other beats by more than 0.15 s wins, and at a tie the one needing least work. Two arms can run today; the held request and the browser's three improvements must be built first.
