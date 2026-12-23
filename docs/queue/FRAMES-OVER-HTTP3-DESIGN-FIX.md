state: done
started: 2026-12-23 06:29 UTC
heartbeat: 2026-12-23 06:31 UTC
by: 1QpTvAJr
outputs: claude/frames-over-http3-design, 8c7d66454, PR 701

## Resume

2026-12-23 06:31 UTC: 8c7d66454 pushed: B1, m1, m3, m4 in frames-over-http3.md, m2 line doc 12 284 B; next: scratch merge onto claude/release-v0, size step, then done
2026-12-23 06:29 UTC: claimed. Next: the brief.

## Result

Done on `claude/frames-over-http3-design` at `8c7d66454` (draft PR 701 updated). Only the page and the line doc changed. Nothing was rerun, and the cell's rows, Results and Verdict stand.
B1: (a) at its best is now named in the options table and the handover table: `cfg.networkChange` `redial`/`recycle`, lab keys `change=redial|recycle`, sourced to `consumer.js` l. 38, `downloader.js` l. 645–652 and `network-change.md` §6, l. 111, l. 146, l. 152, l. 265. Its waits are labelled *theory* and were never run on a phone. The smallest trial now interleaves `built`, `built&change=redial`, `built&change=recycle` and `fetch-fill` in one sitting. Its refutation compares the fill with the best (a) arm of that sitting, not with the 2026-12-10 rows.
m1: the 0.10–0.28 s and 1.5–2.8 s parts now split the whole they come from: switch → re-dialled session ready, 1.77–2.90 s (`network-change.md` l. 199, l. 218). They no longer split the reader's 1.6–2.7 s.
m2: `docs/lines/transport.md` went from 12 945 to 12 284 bytes. Merged onto `claude/release-v0` in a scratch tree it is the same size, with no conflict, and every line doc is within 12 288 bytes.
m3: "50–100 client lines" is now labelled an estimate, not derived (`fetch-range.js` is 38 lines; the rest is not counted).
m4: the page now says that `lab_get.rs` was copied from `claude/htj2k-transports` and extended (+181 −31), not merged, so a conflict is expected there.
Fixture limits as on the page: one emulator on one runner, behaviour only, no phone times.
Gate: only the line-doc size step was run. The diff touches docs only.
For the owner, in plain words: the next phone test is now fair. It races the new HTTP/3 download against WebTransport as shipped and against WebTransport with its built-in reconnect-on-network-change switch turned on, all in one sitting. Nothing was measured again.
