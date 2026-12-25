# LIST-BOUNDED-THEORY-FIX-REVIEW: findings

Blind review of `claude/list-bounded` 754de0bfb..65689270a (PR 891, draft, into `claude/messages-by-metrics`),
2026-12-25, against LIST-BOUNDED-THEORY-REVIEW's B1, B2, m1–m3 and LIST-BOUNDED-THEORY-FIX's plan. The reviewer wrote
none of the work. Fixtures: the rows committed on the branch (`lab/want-message/rows/unheld.jsonl`, `walk-fixed.jsonl`,
`unsent-check.jsonl`), the quinn-proto 0.11.19 source as patched at build, one 4-core cloud container; no visit was run
by this review; nothing here is a phone's time.

## B1: closed

Recomputed from `unheld.jsonl` (r40 JUMP, A and I, rounds 0–3): A 2 418, 901, 1 038, 2 512 ms; I 2 814, 899, 901,
900 ms; the relay's server→client drops 45 953, 0, 178, 41 809 and 49 115, 0, 0, 0, as §1 point 1's table gives them.
`walk-fixed.jsonl`, I r40 BURST: sums 13 956 and 13 707 (median 13 832), slowest 4 592 and 4 446 (4 519), as quoted.
Corrected in place, each dated: `list-with-a-bound.md` §1 point 1, §4's r40 JUMP row and "Lose", §7 and its plain
words; `list-without-a-hold.md` §4 (a) and its plain words (m1's `a2372eeb8`, 8 visits, also there);
`protocol-metrics.md`'s correction. No other number moved.

## B2: closed

* **Read** (quinn-proto 0.11.19 `send_buffer.rs`, as patched): `unsent_len` is `offset − unsent`; `retransmit()` only
  inserts into `retransmits` (`unsent` untouched, asserted `range.end <= unsent`); `discard()` (a reset) sets
  `unsent = offset`, so a reset stream counts 0; only `retransmit_all_for_0rtt` rewinds `unsent`, a client's 0-RTT
  path. `StreamsState::unsent_bytes` sums every send stream. No header, acknowledgement or retransmission enters `U`.
* **Rerun:** `unsent_stream_bytes_are_those_written_and_not_yet_sent` passes. Mutants redone (the fix names none on
  the branch; these are this review's): `offset` alone fails (`server.rs:1146`), `0` fails (`:1144`), `buffered()`
  fails (`:1146`); **survive**: retransmit ranges added to `U`, and only the first stream summed (m3).
* `series-server` tests: 195 passed without `lab-levers`, 226 with, 0 failed. Comment budget ok;
  `patch_crate_test.sh` ok; `patch_crate.sh --check` applies for quinn, quinn-proto, wtransport. `scripts/gate.sh
  --quick` stops at its prerequisites (no `transport_wasm_bg.wasm`; no wasm32 target here): `gate.log`. CI did not run.
* Line docs: the branch already holds `claude/messages-by-metrics`' tip (a fast-forward); none over 12 288 bytes.

## U's reading, rerun on the debug rows (`unsent-check.jsonl`, measured, n = 1 a link, not counted)

Holds: `U` 0 at frame 0 and frame 15 (the second burst's first begin) on both links and at no other begin; at
frame 1, 2 093 730 (r40) against frame 0's 2 113 277 B; later begins (5–14, 20–36) far over cwnd (232–758 kB, as
quoted). So the reading did not drift: §3's conclusion stands. Three numbers do not (m1).

## Minors

* **m1.** `list-with-a-bound.md` §3's check: the zero at frame 15 was read after **508** (r40) and **1 775** (r150)
  relay drops and **32.1 MB** landed, not "about 40 MB and 1 635 / 2 640 lost": those are the visit's totals, 1 127
  and 865 of them after the reading, and no later reading is zero (none was idle). Later begins read **6.6–9.6 MB**,
  not 7.0–9.6 (r150 frame 5: 6 610 k; frame 33: 6 950 k). At r150's frame 1 `U` is 18 245 B short of the frame while
  the relay held 23 B: the shortfall is the bytes sent once, not "what the relay holds". The Result quotes the same.
* **m2.** §1 point 1's table calls its parenthesised figures "the relay's server→client bytes dropped"; they are
  datagrams (`relayTally`'s `overflowed`; A round 0 is 56.3 MB).
* **m3.** The accessor's test has one stream and no loss: a `U` that counted queued retransmissions or summed one
  stream would pass it. The claim rests on the source read above and the debug visit; a second stream and an
  impaired leg in the test would close it. The fix's "fails on 3 mutants" names none on the branch.

## Kept

Nothing outside the brief changed: the accessor (two patches, build.rs rerun lines, `patch_crate.sh`'s list, the
patch test's loop over quinn's patches), the `frame begun` debug line under `lab-levers`, the relay's `--queue-log`,
the rig's `I-bound` arm and `begins`, the rows, the docs. The simpler form: (1) of the brief, one accessor, was taken;
nothing simpler reads unsent bytes exactly. No counted run.

## Verdict

B1 and B2 closed, nothing else changed, no blocker; m1–m3 minors for the gathering row; not merged (the brief).

For the owner: both mistakes are fixed. The short-link jump is now reported as a tie, and the numbers behind it check
out. The limit on how far the server runs ahead now reads the network library's own count of bytes waiting to go out,
which cannot be fooled by resent packets; one test run per link confirms it reads zero when nothing waits. Three figures
in that check's description are slightly off and one test could be stronger; none changes the plan, so the trial can go
ahead.
