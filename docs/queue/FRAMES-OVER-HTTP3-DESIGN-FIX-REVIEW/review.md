# FRAMES-OVER-HTTP3-DESIGN-FIX-REVIEW (2026-12-23)

Blind review of `claude/frames-over-http3-design` at `8c7d66454` (draft PR 701) against its parent `90f7cf3ba`, the
commit FRAMES-OVER-HTTP3-DESIGN-REVIEW read. The reviewer wrote none of the work. Docs only: nothing was run but the
gate's line-doc size step.

## What was checked, and how

| item | how | finding |
| --- | --- | --- |
| nothing else changed | `git diff --stat 90f7cf3ba 8c7d66454`: `frames-over-http3.md` (+15 −12), `docs/lines/transport.md` (trim) | holds: no rows, Results or Verdict facts touched; no code |
| B1, (a) at its best named | options table, new row "at a network change"; handover table, rows "(a) as shipped" and "(a) at its best" | holds. `consumer.js` l. 38 is `networkChange: '"redial" or "recycle": a session dialled at a network change'` verbatim; `downloader.js` l. 645–652 is `networkChanged()` (`redial` → `lost(true, {idle: true})`, `recycle` → `startRecycle()`); `network-change.md` l. 265 "PR 583's lab keys (`change=redial\|recycle`, ...)"; l. 111 the formula `S + min(D_change, D_wt) + T + 2.1R + X(rest + F_partial)` as quoted; l. 152 "no wait beyond the pre-switch median, 76–102 ms (*theory*...)" as quoted |
| B1, the trial and its refutation | §Verdict, the smallest trial | holds: `built`, `built&change=redial`, `built&change=recycle`, `fetch-fill` interleaved in one sitting; (b) read against the best (a) arm of that sitting, "not the 2026-12-10 rows" |
| m1 | handover row (a) as shipped | holds: the parts now split "switch → the re-dialled session ready, 1.77–2.90 s" (l. 199: 1 765 – 1 901 – 2 900 ms; l. 218: "1.77–2.90 s less the dial, about 1.5–2.8 s") |
| m2 | `claude/release-v0` `d38be878b` merged `--no-ff` with `8c7d66454` in a scratch tree: no conflict; the gate's step 88–89 run there | holds: "line docs within 12 288 bytes", `transport.md` 12 284 bytes |
| m3 | §Recommendation | holds: "50–100 client lines (an estimate, not derived ...)"; `fetch-range.js` is 38 lines (`wc -l`); the server's "from the lab path's 236" is the page's own l. 61 (`lab_get.rs` has `mod tests` at l. 238) |
| m4 | §The server change | holds: "copied here and extended (+181 −31), not merged from it, so the two branches' later merge is expected to conflict in that file" |

## Findings

No blocker.

* n1 (minor, a number against its source): row "(a) at its best" gives its bound as "between `S` + 0.3 s and 1.6–2.7 s",
  citing `network-change.md` l. 146, whose upper end is "the line above", l. 145: "WebTransport as it is (the viewer, `T`
  added) | 1.7–3.0 s". The row's own formula carries `T`, so its upper end is the viewer's 1.7–3.0 s; 1.6–2.7 s is the
  lab page's (l. 144), which has no `T`. Either drop `T` and say lab page, or write 1.7–3.0 s. It moves no decision: the
  trial's refutation reads the sitting's own arms, not this bound. Gathered with the file's minors at the end (§Rules
  of this file), no fix row for it alone.
* n2 (minor, wording): the line doc's trim dropped the #701 row's counts ("the fill by `GET` moved 20 of 20, the
  session died 20 of 20"); they remain on the page, which the row links. Acceptable for the size; noted only.

ready to merge: claude/frames-over-http3-design, 8c7d66454

## For the owner, in plain words

The fix does what the first review asked. The next phone test now races the new HTTP/3 download against WebTransport
both as it ships and with its reconnect-on-network-change switch turned on, all in one sitting, and the new path wins
only if it beats the better of those. The quoted client and page lines say what the page says they say. One theory
number is a little low because it leaves out the viewer's transport-file step (1.6–2.7 s should be 1.7–3.0 s); that does
not change the test or its pass mark. Nothing was measured again.
