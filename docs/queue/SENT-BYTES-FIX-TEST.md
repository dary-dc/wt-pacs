state: done
started: 2026-12-22 19:18 UTC
heartbeat: 2026-12-22 19:21 UTC
by: BP7k9cTH
outputs: claude/sent-bytes-fix, 56e6a4ddd, PR 658

## Resume

2026-12-22 19:20 UTC: B1, m1 tests pushed at 65de81109 (three mutants killed); next m3–m5 wording in docs/transport/design.md bbr item and the page §9, then full cargo test, PR 658 body, ledger done
2026-12-22 19:18 UTC: claimed. Next: the brief.

## Result

B1, m1, m3–m5 closed on `claude/sent-bytes-fix` at `56e6a4ddd` (PR 658 updated; code unchanged, tests and wording only).
B1: new test `a_smaller_round_leaves_the_best` (100 packets then 50 inside the ten: window stays 200 packets).
m1: new test `one_packet_delivered_gives_the_floor` (a 1-packet round: window 4 × MTU).
Mutants, one at a time on the file, `cargo test -p series-server delivered_window` (measured here):
`f64::max` → `f64::min`: killed by a_smaller_round_leaves_the_best; the last round (`rates.back()`) instead of the best:
killed by the same; the 4-packet floor removed: killed by one_packet_delivered_gives_the_floor.
m3: design.md's bbr item now says "about 2 × `bbr-delivered`'s server CPU at 150 ms, 3.5–4 × `bbr-bound`'s"
(derived from the page's table: 1 795/870, 935/470; 1 795/445, 935/270).
m4: plain words say "it came back in none of 20 visits per form" in place of "entirely".
m5: "a further 6 points of today's bytes (about 10 % of `bbr-delivered`'s)".
`cargo test -p series-server` green (172 + 8 + 1 + 5); `comment_budget.sh` ok.
Not run: `scripts/gate.sh --quick --no-browser` stops at its prerequisites (no WASM package in this container; not built,
per the procedure): `docs/queue/SENT-BYTES-FIX-TEST/gate.log`. The merge that takes PR 658 still needs a full gate (m6).
For the owner: the review found one test that did not check what its name claimed; two small tests now do, each shown
to fail when the code is deliberately broken, and three sentences of the write-up now name what they compare against.
