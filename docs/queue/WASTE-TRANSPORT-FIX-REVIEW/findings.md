# WASTE-TRANSPORT-FIX-REVIEW: findings

Blind review (this session wrote none of the work nor of WASTE-TRANSPORT-REVIEW) of `claude/waste-transport` at
`3574a5314`, PR 631, against its parent `3c0a0e7a4` and `docs/queue/WASTE-TRANSPORT-REVIEW/findings.md`. 2026-12-22.
Every number below recomputed by this session from `lab/transport-waste/rows/*.jsonl` at `3574a5314` (*measured* means
read from those rows; *derived* means arithmetic on them or on the page's sources).

## What was checked, and held

* **Scope**: the fix touches three files, all docs (`docs/transport/evidence/transport-waste.md`,
  `docs/transport/design.md`, `docs/lines/transport.md`); no code, no rows, no new run. Each correction is a dated note
  where the text was. No queue-row or campaign name enters `docs/`.
* **B1 closed.** Round-0 rises (`hwm_rise_kb`/1024): exact 15.47 (counted WT), 16.33, 15.54, 15.29 (split WT, L-off,
  L-on); view 10.77, 10.88, 8.80, 10.05; idle WT 2.57; relay medians 16.14 and 11.27. Later rounds on the same server rise
  0.00–0.02, so "a fresh server's first session" is the right scope. §6, the table row, the plain words, `design.md`
  *Open* and the line doc no longer say "slow link"; the lever's memory effect is marked relay-only; the 5 000-session
  products carry their unmeasured assumption.
* **B2 closed.** Loss of sent datagrams 46.4–77.3 % view, 57.5–63.6 % exact; exact lost 118 571–159 937 of
  206 347–251 528; medians a MB 2 101/2 112/2 205 exact, 1 473/1 576/1 665 view, max 3 357; MTU 1 200 in 33 of 36,
  1 452 in L-cwnd view rounds 0, 3, 5. All as written.
* **B3 closed.** The `send_window` quote now carries both sentences the finding quoted.
* **m1** counted WT lost in 6 of 24 (88–576); split 17 of 36 QUIC visits (44–15 889), all 6 split-exact WT; max
  982.6 datagrams a MB (view L-on round 1), 1.40× the floor; split WT medians 759.7 exact, 706.5 view. **m2** stream
  bytes 1 411–1 430, so 699.3–708.7 datagrams a MB, `sendmsg` 29.1–29.5, wire 1.015–1.029×, AEAD calls 11.5–11.6×;
  the prediction's ratio 54.4/29.5–60.4/29.1 = 1.84–2.08. **m3** WS ticks 8–9 exact, 2–3 view, user 0–1. **m4, m5, m6**
  as listed: the quinn path named, code reading labelled theory, the CPU answer under *Decided*.
* **Gate**: docs only; not run here (the container has no built WASM client, as the fix row found).

## Minor (none changes a verdict or a decision; one fix row, appended)

* **n1 · A unit (pre-existing, missed by both earlier sessions).** `hwm_rise_kb` is `/proc` `VmHWM` − `VmRSS`
  (`run.mjs` 80, 128), in KiB; `summary.py` divides by 1024 and the page quotes the result as MB, beside frame sizes and
  a bandwidth-delay product in decimal MB. So 16.14 is 16.9 MB, 11.27 is 11.8, 3.70 is 3.9, 15.3–16.3 is 16.0–17.1,
  8.8–10.9 is 9.2–11.4; the 5 000-session products 81/60/56/19 GB are 85/63/59/19 GB (*derived*). Either label MiB or
  convert; the ratios move by 5 %.
* **n2 · A ratio extended past its floor (the fix's).** "7× (15–19×) the floor of one frame plus the path's
  bandwidth-delay product" now covers loopback, but 0.6 MB is the relay's floor (0.485 MB view frame + 0.1 MB). On
  loopback the floor is the frame plus under 0.1 MB, so view's loopback ratio runs to about 22× (10.88 MiB = 11.4 MB
  over 0.485–0.585 MB, *derived*). State the loopback ratio on its own floor.
* **n3 · Plain words state a cause §6 calls theory (the fix's).** "a session parks 9 to 16 MB of frames in the server"
  — §6 now says "that it is the send window there is not shown"; and on loopback only a fresh server's first session
  shows it (the allocator keeps it after). Say "memory", and "a fresh server's session".
* **n4 · Rounding.** ACKs by RFC 9000's every second packet: half of 699.3–708.7 is 349.7–354.4, so 350–354, not
  350–355 (§2 table and §6 table).

Left as is, deliberately: Amendment 4's "on a link slower than the reader … (*theory*)" is pre-registered text, labelled
theory, and §6 corrects its scope; rewriting it would rewrite a protocol after its rows.

## Verdict

Every blocker and minor of the first review is corrected in place and recomputes from the rows. The CPU and wire answer
and the memory finding's corrected scope hold. n1–n4 are wording and unit fixes in the same three files that change no
conclusion: appended as WASTE-TRANSPORT-UNITS and its review.

ready to merge: claude/waste-transport, 3574a5314 (n1–n4 may land on it before or after, through their own row).
