state: done
started: 2026-12-20 20:18 UTC
heartbeat: 2026-12-20 20:21 UTC
by: cLjkhfy4
outputs: findings in docs/queue/NETWORK-CHANGE-THEORY-FIX-REVIEW.md; PR 576 at 3045b36c5 reviewed, not merged

## Plan

Reviewing the fix of `docs/transport/evidence/network-change.md` on `claude/network-change-theory` (PR 576), b09888154 → the
fix's tip, against NETWORK-CHANGE-THEORY-REVIEW's findings B1, B2, n1-n8. Decided: findings only, here; not merged. A session
(cLjkhfy4) that wrote none of the study (7CvumxRP), its review (BepuuBZ8) or the fix (kdBsCVFg).
1. The diff b09888154..tip: nothing changed outside the findings' asks (`git diff --stat`, read every hunk).
2. Each finding: closed or argued, with the line that closes it.
3. Every new quote re-fetched (Chromium 159.0.8154.59 files by sha256 prefix, Android `Network.bindSocket`, RFC 9000 §9.2).
4. Every new number and band recomputed with my own script from the raw rows and the formulas' terms.
5. `scripts/check_links.py` on the tip. Blocker: a finding not closed, a wrong number or quote that moves a conclusion.
Blockers left after this second round: state blocked for the owner.

## Findings

Read: `docs/transport/evidence/network-change.md`, `docs/transport/design.md`, `docs/lines/codecs.md` on
`claude/network-change-theory`, b09888154..**3045b36c5** (PR 576), against NETWORK-CHANGE-THEORY-REVIEW's findings. A session
(cLjkhfy4) that wrote none of the study (7CvumxRP), its review (BepuuBZ8) or the fix (kdBsCVFg). **No blocker.**

**Closed.** B1: §2's new row "who notices, and which network a move may use", §4's assumption paragraph (`S + D_wt` for every
stack, *theory*; HTTP/3 and native bands "upper bounds"), §Answer (2) with a dated correction in place, design.md's handover
line, the plain prose. B2 as the review worded it: §4's new table, every kept switch × four reader states, each cell a band or
"no band: <term> has no row". n1 (§5 −0.030 to +0.017 / +0.020 to +0.024 s), n2 (28.7–29.0 s in §1, §2, §5), n3 (5.38–5.52 s),
n4 ("the first"; later frames 239–441 ms), n5 (IPv4/IPv6 and VPN split; the carrier row argued as one switch), n6 (`T` 2R–3R,
+ up to 5 s: `downloader.js` `dialMs: 5000`, `AbortSignal.timeout(deadlines.dialMs)`), n7 (bands on the first waiting
frame's own time; sizes said unread), n8 (upper bound, RFC 9000 §9.2 quoted). The diff touches nothing outside these asks.

**Quotes re-fetched 2026-12-20, verbatim.** Chromium `159.0.8154.59` (googlesource `?format=TEXT`), sha256 prefixes all
match: `quic_session_pool.cc` `1ea765b9c160` ("// Broadcast network disconnected to all sessions." →
`session->OnNetworkDisconnectedV2(...)`, gated on `params_.migrate_sessions_on_network_change_v2`); `quic_chromium_client_session.cc`
`829f8af76ce4` ("// Attempt to find alternative network." → `FindAlternateNetwork` → `MigrateNetworkImmediately`); `features.cc`
`5e6e0b2664c8` (`kMigrateSessionsOnNetworkChangeV2Default` = `FEATURE_ENABLED_BY_DEFAULT` under `IS_ANDROID`), wired by
`quic_context.h` `a6efb8f6292c` (`migrate_sessions_on_network_change_v2 = base::FeatureList::IsEnabled(...)`);
`dedicated_web_transport_http3_client.cc` `13f494746974`: 0 `NetworkChange` matches. Android `Network.bindSocket`: found.
RFC 9000 §9.2's two sentences: found, inside §9.2.

**Recomputed** (own script, the 2026-12-10 rows): §5 switch → `resumedAt` 1 765–1 901–2 900 ms; first waiting frame 191–397 ms
after; later frames 239–441 ms; server start 0.69–0.75 s before with the offset, −0.030 to +0.017 / +0.020 to +0.024 s without;
old session's last row 28.70–28.98 s. §4: 0.29–0.63 s (2.1R + first frame), 0.20–0.40 s, 1.6–3.0 s and 0.25–0.8 s (+ 3R),
1.7–3.0 s (+ 2R–3R), 1.5–2.6 s (− 1.1R), 0.05–0.17 s, 0.05–0.11 s, 262 144 B (512² × 8 bit, FIXTURES.md) in five rounds from
12 000 B: all hold. `scripts/check_links.py` at 3045b36c5: 0 unresolved.

Non-blocking:
* **m1 (two upper ends of the new "nothing asked" cells are not supported by the rows).** "At most the reading-pace band"
  assumes an ask after the switch waits no longer than the measured one, but the measured waiting ask came only
  `a` = 369–498 ms after the switch (frame 9, all 8 rounds). An ask at the switch instant waits switch → `resumedAt` + its
  frame: 2.03–3.09 s per round (*derived*, if the dial waits for `S`, not the ask's own write). Wi-Fi back: an ask just
  after the old session's last frame waits up to 1.10–1.48 s per round (*derived*; the death's instant is not in the rows),
  not 0.65 s. Fix: Wi-Fi lost "0.29–3.1 s", Wi-Fi back "0.20–1.5 s", and say the measured 1.6–2.7 s holds for `a` 0.37–0.50 s
  only; the half-frame cells' tops move by the same (3.4 s, 1.6 s). No conclusion moves.
* **m2** The other four stacks have bands for Wi-Fi lost at reading pace only; the table's lead sentence gives the rule
  ("the same term change") but not the reason per missing cell. One clause would close it: "no band: `D_os` has no row;
  each is at most the WebTransport cell less its Wi-Fi-lost row's difference".
* **n1** §Answer (2) "notices only by a failed write or its blackhole close" omits the downloader's 3 s stall that §4's
  `D_wt` names (it fires for a fill only, so the reading-pace claim stands).
* **n2** `docs/lines/codecs.md` on the branch still says "owed: the fix's review"; whoever next writes the branch updates it
  (this row writes no branch).

## Resume

2026-12-20 20:18 UTC: plan pushed; reviewing b09888154..3045b36c5 on claude/network-change-theory. Next: diff read, quotes re-fetched, numbers recomputed, findings here.
2026-12-20 20:18 UTC: claimed. Next: the brief.

## Result

Done 2026-12-20: the fix of `network-change.md` (`claude/network-change-theory` 3045b36c5, PR 576, draft, not merged) reviewed blind; no blocker.
B1, B2 and n1-n8 closed as the review asked; the diff touches nothing else. Every new quote re-fetched 2026-12-20 and verbatim: four Chromium 159.0.8154.59 files (sha256 prefixes match; the Android default traced through `quic_context.h`), Android `Network.bindSocket`, RFC 9000 §9.2.
Every new number recomputed from the 2026-12-10 rows with a script of my own; all hold but two upper ends (m1): an ask at the switch instant would wait 2.03-3.09 s off Wi-Fi (not "at most 2.7"), and up to 1.10-1.48 s back on Wi-Fi (not 0.65); derived, one phone, one carrier, 8 rounds. No conclusion moves.
m2: the other stacks' missing cells want a one-clause reason. n1: §Answer omits the 3 s stall. n2: the codecs line still says the review is owed.
Checked: `scripts/check_links.py` 0 unresolved at 3045b36c5. Findings in `docs/queue/NETWORK-CHANGE-THEORY-FIX-REVIEW.md`.
In plain words: the corrected study now says the right thing: a moved connection still waits for the phone to switch networks, but Chrome's own HTTP/3 and native apps hear about the switch at once, so they might save more than Chrome's WebTransport would; the first proposed measurement decides it. Its new per-situation estimates are right except two worst cases, which are about half a second too optimistic. That changes no conclusion, so the study is ready for you to read.
