# CONTROLLERS-BY-THEIR-CODE-FIX-REVIEW: PR 939 after its fix

Blind review (2026-12-26) of `claude/controllers-by-code` at `212c61e99` against `ba1c2db59`, by a session that wrote none of it.
The diff is `docs/transport/controllers-in-code.md` (+75 / −45 with the line doc) and `docs/lines/transport.md` (two lines). Every hunk maps to B1, B2 or m1-m8; nothing else changed.

## How each changed cell was read (source, at the page's §0 commits)

* quinn-proto 0.11.19: the crates.io tarball, SHA-256 `0e750cca…` as pinned. Read there: `cubic.rs` :11, :51-56, :102-106, :111-113, :131, :146-147, :160-163 (the increment adds one MTU at most, `cwnd_inc = 0` drops the rest), :174-180, :185-195, :201-213; `min_max.rs:114`; `connection/mod.rs:1615` (`self.path.challenge.is_none()`), :1618-1624, :1622; `bbr/mod.rs:213-218` (expiry from `probe_rtt_last_started_at`, set only at :235, never by a lower RTT).
* `patches/quinn-proto-0.11.19-port-only-mapped.patch` at `f238db91`: compares `to_canonical()` addresses, as §1 now says.
* PR 2481 head `0ebaf7e2`, `bbr3/mod.rs`: :772-790 (`full_bw_count`), :1093-1108 (the expired stamp takes the next sample), REFILL at the default gain (:1008-1017), then UP at 1.25 (:1214-1222, :2019). `handle_restart_from_idle` (:1245) leaves `full_bw_count` alone, and so do noq `main` `e8516f8c` and PR 936 `27f1334d`.
* noq's pacer: 15 tests on `main`, 16 on PR 936; burst `clamp(2 ms of rate, 10, 256)` with a 10 ms cap (`pacing.rs:242-250`, :298-310).
* PRs 3101 and 3102 against their merge base on `0.11.x`: +90/−10 and +311/−85, so +401/−95.
* QUICHE `211fce41`: `bbr_sender.cc:179` and `bbrx_simulator_test.cc`, with 98 definitions and 162 instances by its instantiations. Cloudflare quiche `39247d72`: `bbr2.rs:559`. msquic `26aef115`: `bbr.c:447`. s2n-quic `21651ab5`: `hybrid_slow_start.rs:64`, on only when the env var is set (:202). Restart from idle is present in picoquic, ngtcp2, s2n-quic and mvfst's `Bbr3` at their commits, and absent from the other three.
* `docs/adr/stream-shape.md` §Adopted at `f238db91`: "costs in none of 30 readings … and helps in 18", and "on LOSS 14 of 30 `bbr` visits lost 4.2 to 17.4 MB, … 0.1 to 0.7 MB".
* PR pages, read 12-26 with a page reader:
  * PR 2481, 12-09, a maintainer: "I've asked for another round of review from Claude", the 7/9 Gbps sentence and the pacer figures "Measured with a real `poll_transmit` loop at MTU 1200".
  * PR 2481, 12-09, a user: the reply ("I didn't see it on this head", "within 1.002x") and the 50 Mbit/s policer row with "All three get 95–100% of the limit.". The same user also writes "I used an AI assistant to help run these measurements" and "I checked the numbers myself".
  * PR 2481, 11-20, a user: 128–142 against 245–299 ms, 0 against 119–207, and the 2 % quote.
  * PR 3102: "(as Linux's `tcp_rate.c`)".
  * Issue 3017: "sitting unreviewed since August and has conflicts now".
  * PR 2798: closed, not merged, by a maintainer on 11-22. Its description says "the fix has been in production in our fork".
  * The page reader could not open 2481's hidden items. The comments cited here were visible.

## Closed

* **B1**: closed in §2.4, §3, §6.3 and §7 as the brief words it. The policer's 95-100 % is there, with the cost restated as bytes resent. So are the 11-20 rows, the 12-09 review as an AI-assisted review with its `poll_transmit` source and the same-day dispute, and §Adopted's 18 of 30 helped, none cost, and LOSS 14 of 30 losing 4.2-17.4 MB.
* **B2**: closed. Cubic is capped at one MTU per ACK, with no burst. The derived paragraph now says REFILL then UP, Startup only across the first one to three images, and that ProbeRTT runs when the stamp expires inside an image. §2.5 names the four stacks that restart from idle and the three that only handle quiescence.
* **m1-m8**: closed. The fix's one departure is right: the path-validation check is `connection/mod.rs:1615`, not `:1617`.

## Minors (doc wording only; for the row that gathers minors, no fix row)

* n1, §2.4 (PR 3102): the fix writes "about 0.5 s of queue (our arithmetic on its figures)". That is the PR's own figure: its description says "standing queue 0.5 s before, 0.11 s after". m4 was right only that "about" was not in the quote. The cell should give the author's figure, labelled measured, simulation.
* n2, §3 (the policer): "20 ms" is the round-trip time ("20 ms RTT").
* n3, §3 (11-20): "live video at 15 Mbit/s over 40 ms, 40 Mbit/s" should read as the post does: "40 ms RTT, 40 Mbit/s, 0.5% loss, video 15 Mbit/s, 60 fps". The workload is a synthetic video stream.

## Checks

* Merged in a scratch tree onto `claude/release-v0`, with no conflict. Every line doc is within 12 288 bytes (`transport.md` is 12 215).
* `scripts/gate.sh --quick` stopped at its prerequisites, because this container has no built WASM client (`gate.log` beside this file). CI did not run. The change is docs only.

ready to merge: claude/controllers-by-code, 212c61e99
