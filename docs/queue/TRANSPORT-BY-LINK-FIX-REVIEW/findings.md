# TRANSPORT-BY-LINK-FIX-REVIEW: findings

*Blind review, 2026-12-23, of PR 697 at the fix's commit (`claude/transport-by-link` `c2f93d317`, written by `sCh9K7K5`)
against `docs/queue/TRANSPORT-BY-LINK-REVIEW/findings.md`; this review by `HaQBBgHi`, which wrote none of the fix. Theory
page, no run.*

## Closed, as worded

* **B1.** ENT is in §2 with `stacks.md`'s numbers and limits, each re-read on the PR's tree: WS 0.842, H2-fill 0.847
  (§6.1); 42 of 64 visits cut by the 12 h stop; "ENT's ratios rest on five paired rounds (each arm's n = 5" (§6.5 item 2,
  verbatim); fills 176 s against ~9.6 s, "the kernel's TCP arms bear it better (×0.84–0.86)", "A property of this jitter
  model, not of a radio: the enterprise row is not decided here" (§6.3, verbatim); the form "2 ms, jitter 10 ms reorder,
  90 Mbit, 2 000 pkts", delay "one way, each direction" (§5.3), so the page's "4 ms round trip" is right. Every "only"/
  "once" corrected in place with its old wording (§1, §2, §6, §7, T6, the line's row); rule D's "no row on file" likewise.
  quinn-proto 0.11.19 (the crate from crates.io, the version `Cargo.lock` resolves): `packet_threshold: 3`,
  `time_threshold: 9.0 / 8.0`, the doc sentence and `packet_too_old || largest_acked_packet >= packet + packet_threshold`
  all verbatim; `server/src/` sets neither. Verdict kept with ENT argued (§6); the test gains an ENT cell.
* **M1.** §5's race recomputed (*derived*): 1 532 − 1 339 = 193; 2.15 MB at 300 Mbit/s = 57 ms, at 1 Gbit/s 17 ms;
  193 − 57 = 136 ("~135–190"); F0 534/442, 204, 514/447, 182, 843/849 match `fast-link.md` §7's table; 2.15 ÷ 34.4 = 6 %;
  0.00215 GB × 573 = 1.2 ticks. Its rejection is argued.
* **m1** (line 69), **m2** (~190 ms named once, the medians' wording withdrawn), **m3** (AD cited, the send window 10 MB =
  8 × `STREAM_RWND` in quinn, the server's default `None`), **m4** (one scroll row, the search named), **n1** (63–64 for
  H2 and WS together), **n2** (left "not read", as allowed).
* Nothing else changed: the fix's diff is the page, T6 and the line's row. `scripts/check_links.py`: the same 3 old
  unresolved paths. The branch's base is `claude/fast-link-run`'s tip `2d42a6871`: the merge is the branch.

## Written by this review, at the brief's word

* **The owner's table of misleading cases was not on the page** (§4 had prose on three of the five cases, none on the
  dock as a misleading case or the proxy). Written on the branch, `14e859023`, theory only, each "real for our readers"
  labelled a judgement, costs from §2's rows. It has had no reader but its writer.
* **The line doc was over the gate's 12 288 bytes** (12 389 at `c2f93d317`, on the merged tree too): trimmed to 12 255
  in the same commit (the row's own entry shortened, one parenthesis in §Pointers dropped).

## Minor and nit

* **n3.** §2 *Theory from these sources*: "quinn … cuts its window at each" reordered packet. quinn's Cubic ignores a
  congestion event for a packet sent before its recovery start (`src/congestion/cubic.rs` `on_congestion_event`), so it
  cuts at most once a round trip; the argument's sign stands. A wording minor, for the gathering row.

## Verdict

No blocker. **Ready to merge: `claude/transport-by-link`, `14e859023`** (into `claude/fast-link-run`; not merged here).
