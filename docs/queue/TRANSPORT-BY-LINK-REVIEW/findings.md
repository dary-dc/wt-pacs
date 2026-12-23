# TRANSPORT-BY-LINK-REVIEW: findings

*Blind review, 2026-12-23, of PR 697 (`claude/transport-by-link` `2c04503b3`, into `claude/fast-link-run`): a theory page,
`docs/transport/evidence/transport-by-link.md`, with the T6 line of `docs/transport/design.md` and a row of
`docs/lines/transport.md`. Written by session `UoPkfTXV`; this review by `DjTEwa2h`, which wrote none of it. No run is part
of the page, so §Reviews' measurement checks reduce to: are the numbers the rows on file, are the derived ones right, are
the sources verbatim, does the claim stay inside the fixtures.*

## What was checked, and held

* **Measured numbers against the rows cited** (all on the PR's tree): `fast-link.md` §7 (F ratios ×1.01, ×1.27, ×1.00 with
  WS 2.6 % behind against the A/A, ×0.88; the two starts, WT fast 0.82 / slow 1.14 at 300 · 40 with n 1 / 9, 0.55 / 1.01
  at 1000 · 40 with 5 / 5; F0 534 against 442; F − F0 991 against 897; G 169 against 63–64); `stacks.md` §6.1 (LOSS WS 0.962,
  HOL 0.871, LTE 0.859 not conclusive, CPU 0.145 of 573 ticks a GB, CPU-C 0.695); `exact-frames-under-loss.md` §11 (F WS
  ×1.01–1.06 at 40 ms and ×1.05–1.14 at 150 ms; J at the 40 ms forms ×0.81–0.94 from the table's medians, 1.80/2.23,
  1.82/2.05, 1.79/1.90, 1.77/2.13); `claude/jump-wait` `a-jump-during-a-fill.md` §6 (J ≥ 0.69 s sooner, 0.7 and 0.8–0.9 s
  in plain words); `ARCHITECTURE.md` (16 of 16, 6.55 s, 4 004 ms); `wire.md` §1 (777 against 830 ms). All as cited.
* **Derived, recomputed:** 1 514 − 1 339 = 175 ms; 843 − 664 = 179 ms; 1 532 − 1 339 = 193 ms ("~190"); 991 − 897 = 94 ms;
  573 × 0.125 = 71.6 ticks/s = 0.72 of a core, × 0.145 = 0.10; 3 round trips × 40 ms = 120 ms; 63 ÷ 169 = 0.37.
* **Sources re-read today, verbatim:** MDN browser-compat-data 8.1.14 (`data.json` from the npm package): every cell of §3's
  table, `type`, `downlink`, `rtt`, notes word for word; the WICG Network Information draft (the `type` sentence, both
  roundings, "private address space"); Android `NetworkCapabilities` (first-hop bandwidth, Ethernet, VPN, NOT_METERED
  sentences, "Generally, apps should normally have little reason to check for the type of transport");
  `ConnectivityManager` (`ACCESS_NETWORK_STATE`); Apple `NWPath.linkQuality` (introduced 26.0 on iOS and macOS, the abstract
  verbatim) and `isExpensive`. **Not re-read:** the Windows and NetworkManager pages (the Microsoft page did not return
  through this container's fetch), `NetworkCallback`'s two sentences.
* **The brief's four parts** are each answered, a page and an app separately, the Wi-Fi roam counted, "is a rule worth its
  code" and the smallest test stated; the claims are labelled and the scope is named. Links: `scripts/check_links.py`
  reports the same 3 unresolved paths at the parent `2d42a6871` and at `2c04503b3`, none from this change. The PR is a
  draft into `claude/fast-link-run`, as the brief's row says; no CI run reports on its commit (docs only, not a
  `claude/release-*` branch).

## Blocker

**B1. A second cell where WS leads F by more than the bar is on file, in a document the page cites, and is left out; the
page's "only" and rule D's "no row on file" are then untrue.** `stacks.md` §6.1, cell **ENT** (2 ms, 90 Mbit/s, a uniform
10 ms jitter with reorder, 2 000-packet queue; §3's table names it "enterprise Wi-Fi", "a hop tail of p99 ~250 ms hits the one-byte-stream arms on reordering, not loss"): "WS 0.842, H2-fill 0.847 (faster)", and §6.3: "the
kernel's TCP arms bear it better (×0.84–0.86)". Its limits are on the same page and must travel with it: cut by the 12 h
stop at 42 of 64 visits, **unbalanced** (§6.5 item 2: "ENT's ratios rest on five paired rounds"), every arm's fill ~18× the
prediction, and "a property of this jitter model, not of a radio: the enterprise row is not decided here"; WT-TS is the
11-18 build, Chromium 157, the TUN relay. So:
* §1 and §2's "Where they part by more than the bar, in WS's favour, on F: only 300 Mbit/s · 40 ms" is false as written.
* §2's table has no reordering row; its first lossless short-RTT line (90 Mbit/s · 2 ms, tie) is the same rate and
  round trip as ENT without the jitter, which reads as if 2 ms at 90 Mbit/s were settled.
* §5 rule D: "no row on file shows a link where the server's view would pick WS and be right". ENT is such a row: what
  parts the arms there is reordering on the path, which neither a page nor a system's link type sees (*theory*), and which
  the server sees (quinn's loss detection counts reordered packets as lost past its packet threshold; the kernel's TCP
  adapts to reordering: *theory*, to be quoted from each stack's source if the fix leans on it).
* It bears on the owner's idea directly: the one WS lead on file that is not WT's start is on a **wireless** form, the
  opposite of "a WebSocket on a wired, clean link, QUIC on a wireless one" (*measured*, with ENT's limits).
* The T6 line of `design.md` ("WS's one clean lead is WT's per-visit slow start") and the plain words ("ahead only once")
  carry the same omission.
Whether the verdict survives is the fix's to argue: ENT's lead is from a jitter model the page that measured it calls
unrepresentative, measured unbalanced, on an older build. A verdict that stands must say so with ENT in the table; rule D
may become the one rule with a row behind it, and the smallest test may need a reordering cell.

## Major

**M1. A race is not weighed, though T6 names it and §5 rule A mentions it.** Rule C rejects switching *after* frame 0
(≤ 94 ms to win against ~120 ms + TCP's ramp), but not dialling both at once and keeping the one whose frame 0 lands first.
On §2's rows (*derived*): at 300 · 40 slow, WS's F0 442 beats WT's 534, and WS's F 1 339 against WT's 1 532 wins ~190 ms in
9 of 10 visits; in a fast start WT's F0 ~204 wins and nothing is lost; at 1000 · 40 slow the race picks WS at 843 against
WT 849, a tie. Its costs are a second handshake on the server, a frame's bytes sent twice (~2.15 MB) unless the loser is
cancelled at its first byte, and code in the client. It is the rule that captures the one clean lead without telling the
link; the page should cost it in §5 and say why it does not earn its code (e.g. the slow start is a defect already owned,
WT-START-MODE) or that it does.

## Minor

* **m1.** §2 "Neither gap exceeds the bar at 20–40 ms": with both on `bbr` WS is ×1.01–1.06 at 40 ms, so up to 6 % *behind*,
  beyond the 5 % bar in WT's favour. Say "neither exceeds the bar in WS's favour".
* **m2.** The stake: "~175 ms" (medians) in §2 and "~190 ms" (slow-start median) in §5 and "about 0.18 s" in §7 describe
  the same gain two ways; name which, once (`fast-link.md` §7 says the 40 ms medians "describe neither" start).
* **m3.** `stacks.md` §6.1's AD cell (an ask during a fill: WS 0.718 on PUB, 0.448 on LTE) is a jump on file not in §2; the
  "the jump is WT's release" paragraph should cite it, and whether JUMP-WAIT's fix reaches it (same cause or not, *theory*).
* **m4.** The brief's (1) asks for the scroll; §2 has G and one "scroll tie" (90 Mbit/s · 2 ms). Say that no other scroll
  row is on file, or cite one.

## Nits

* **n1.** §2's 300 · 40 G "63 against 169": `fast-link.md` §7 gives H2's and WS's as 63–64 together; say which.
* **n2.** §4 Linux: permission "not read"; NetworkManager's D-Bus reads are polkit-governed (*not read here either*);
  leave as "not read" or quote it.

## Verdict

**Not ready to merge.** B1 blocks: the page's central "one cell" claim and rule D's dismissal rest on omitting a row on
file. Fix row TRANSPORT-BY-LINK-FIX and its review appended to `docs/queue-measure-2026-12-22.md`.
