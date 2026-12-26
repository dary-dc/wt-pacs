# CONTROLLERS-BY-THEIR-CODE-REVIEW: findings on PR 939

Blind review (2026-12-26) of `docs/transport/controllers-in-code.md` on `claude/controllers-by-code` at `ba1c2db59`. This session wrote none of it.
Every cell was read again at the page's §0 commits. Those commits were all found, and the crate's SHA-256 matches `scripts/patch_crate.sh`.
The six quinn-proto files read are byte-identical in the crate and at tag commit `8192ed39`. The PR and issue pages were read with a page reader on 12-26.
Working notes, cell by cell: `notes.md` beside this file.

## What holds (source)

* §1: every claim the brief listed is in quinn-proto 0.11.19 at the line given, and so are the four further defects. One exception: `min_max.rs`'s `window: 10` is at `:114`, not `:25`.
  The `on_ack` call is at `connection/mod.rs:1618-1624`, flag `:1622`, not `:1615-1621` / `:1620`.
* §2.2: the quotes from BBRv1 draft-00, RFC 9002 and RFC 9438 are verbatim.
* §2.3: lines checked at `f238db91`.
* §4: the line counts, the textual conflict between 3101 and 3102 in `bbr/mod.rs` (reproduced on `0.11.x`) and the 64 lines of patch files are right.
* §2.4: the pacer, filter, sample, initial-rate (≈266 Mbit/s) and restart-from-idle cells are right, and so are noq's `CHANGELOG.md:558` and the test counts as stated.
* §2.5: every default, loss threshold, ProbeRTT interval and cited file:line is right, and so is "six of seven default to CUBIC".
* The correction to `transport-conclusions.md` holds. Draft-06 has a 5 s ProbeRTT interval; draft-07 has none.
* §6's points 1, 2, 4 and 5 stand.

## B1 (blocker): the measured evidence from the PR pages is one-sided, and one figure is credited to the wrong source

The next row, CONTROLLER-DECISION, takes this page as its evidence. The page's §3, §6.3 and §7 build the case against quinn's BBR on these pages.

* PR 2481, 12-09, the policer table: the page quotes the loss rates (50.6 / 17.0 / 0.23 %). The same table gives 95-100 % of the policed rate for all three controllers. The poster says an AI assistant helped run the measurements and checked the numbers themselves.
  Put plainly: on a policer the cost is the bytes resent (≈ 2× sent per byte needed), not the reader's throughput. §7's "half of its packets lost" needs that clause.
* PR 2481, 11-20, a user, live video at 40 ms, 40 Mbit/s, 0.5 % loss: the **old** BBR beat the PR's BBRv3. Frame p99 was 128-142 ms against 245-299 ms, and 0 against 119-207 frames later than 200 ms in 25 s. The user puts it down to v3's 2 % loss rule. The page leaves this out.
  It is the clearest measured point in quinn's own threads for "loss moves nothing", and it bears directly on the decision between the old BBR and a BBRv3.
* §2.4 says "a maintainer measured" the "about 7 Gbps against about 9 Gbps" result and the pacer's "up to 2×". That is an LLM-assisted review the maintainer posted ("I've asked for another round of review from Claude").
  The 2× figure comes from a `poll_transmit` loop at MTU 1200, not from loopback. A contributor replied the same day that they did not see it on that head.
* For balance, also worth giving: our own adoption evidence, `docs/adr/stream-shape.md` §Adopted at `f238db91`. Under `bbr`, ranked streams cost in none of 30 readings and helped in 18, on five relay forms (measured, ours).
  The same section gives LOSS's 14 of 30 `bbr` visits losing 4.2-17.4 MB. The page quotes only the iid fill against the 56/80 overflow.

## B2 (blocker): derived claims in §2.1 and §2.4 that the code does not support

* §2.1, Cubic, *t* over idle: "each add up to `(W_cubic − cwnd)/cwnd · mtu` … a burst into the queue" is not what the code does.
  The growth is capped at one MTU per ACK and the remainder is dropped (`cubic.rs:160-163`). After a quiet read the window grows at most as in slow start; it does not burst. The row should say so.
* §2.4, the derived paragraph:
  * "ProbeRTT never runs (each restart from idle refreshes the min RTT)" has the wrong mechanism. Restart from idle only blocks ProbeRTT on the first ACK. An expired stamp takes the next sample (PR 2481 `bbr3/mod.rs:1093-1108`), and ProbeRTT does run when the expiry falls inside an image.
  * "Startup can last across images" holds for only about one to three images, because `full_bw_count` is not reset on idle (2481 `:772-790`, the same in all three). So noq `main`'s unpaced Startup "per image" and the "1 BDP of queue at the head of each" hold only for the first few images.
  * An image opens in REFILL at gain 1, then UP at 1.25. It does not open with "a 1.25 × probe".
* §2.5's bold line, "restart from idle", holds only for picoquic, ngtcp2, s2n-quic and mvfst's Bbr3. QUICHE, Cloudflare quiche and msquic only handle quiescence: they suppress one ProbeRTT or postpone the min-RTT stamp (`bbr_sender.cc:179`, `bbr2.rs:559`, msquic `bbr.c:447`).

## Minors (gathered with the fix)

* m1: every `cubic.rs` line in §2.1 is wrong for 0.11.19. The right lines are: app-limited `:102`, slow start `:111-113`, *t* `:131`, increment `:146-147`, congestion event `:167-182`, β and fast convergence `:185-195`, persistent congestion `:201-213`. NewReno's lines are right. Also see §1's two line drifts above.
* m2: missing from §2.2's ProbeRTT row. quinn's expiry is 10 s since the last ProbeRtt *start* (`mod.rs:213-218`). Draft-00 §4.3.5's is 10 s without a lower RTT: "if the RTProp estimate has not been updated (i.e., by getting a lower RTT measurement) for more than ProbeRTTInterval = 10 seconds". So a busy connection dips every 10 s even when its min RTT is fresh.
  Also missing: ACKs are not given to the controller while a path is being validated (`connection/mod.rs:1617`).
* m3: the server's quinn-proto carries `port-only-mapped`, which changes the `migrate()` test §1 quotes (IPv4-mapped addresses are compared canonical). §1 says "as the server builds it" but quotes the unpatched line without saying so.
* m4: quotes that are not verbatim:
  * PR 3102 has "(as Linux's `tcp_rate.c`)" with no "does", and no "standing queue about 0.5 s".
  * "unreviewed and conflicted" is not on issue 3017. A user wrote "sitting unreviewed since August and has conflicts now".
* m5: PR 2798 was closed by a maintainer on 11-22. §5 lists it as pending.
* m6: draft-07 corrections:
  * The precautionary probe is in draft-07 §5.3.3.6, not §5.3.3.9.
  * Draft-07 calls `bw_lo` and `inflight_hi` `bw_shortterm` and `inflight_longterm` (§2.2, §2.4).
  * PR 2481's Startup-loss **C** is against draft-07's pseudocode only. The same section's prose ("in fast recovery for at least one full packet-timed round trip") agrees with 2481.
* m7: counts:
  * s2n-quic's HyStart++ is off by default (`hybrid_slow_start.rs:64`, env `S2N_UNSTABLE_USE_HYSTART_PP`), so the cell should not read "yes".
  * QUICHE's "106 simulator cases" is the number of lines naming a test macro. It is 98 definitions, about 163 instances.
  * The test counts are not counted alike: pacer tests are counted for 2481 only. noq `main` has 15 and PR 936 has 16.
  * noq `main`'s burst is clamp(2 ms of rate, 10, 256 datagrams) capped at 10 ms.
* m8: "about 400 lines" is the insertions alone (+401 / −95); it should say so.

## The advocate for quinn as it is

The strongest case the page leaves out:

1. The product's own adoption evidence (B1).
2. The live-video result where loss-blindness wins against a BBRv3 (B1).
3. Throughput parity under the policer (B1).
4. PR 2798's author says their patched old BBR "has been in production in our fork". That is the only production word on these pages, and it is for a patched build.

Against the advocate: no page says the unpatched old BBR works well. PR 2481's author wrote that it "doesn't seem to me like it was ever in working condition".
The source defects stand as the page gives them. The advocate's case changes what the page may conclude about cost, not what the code does.

## Verdict

Not ready to merge. Fix rows CONTROLLERS-BY-THEIR-CODE-FIX and CONTROLLERS-BY-THEIR-CODE-FIX-REVIEW are appended, and CONTROLLER-DECISION now also needs CONTROLLERS-BY-THEIR-CODE-FIX-REVIEW.
CI did not run on this review. It changes no file of PR 939.
