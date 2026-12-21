# NETWORK-CHANGE-RANKING-REVIEW: findings

Blind review, 2026-12-21 20:22–20:55 UTC, of `docs/transport/evidence/network-change-ranking.md` on
`claude/network-change-ranking` at `e25edf82a` (draft PR 594, into `claude/release-v0`), against NETWORK-CHANGE-RANKING's
brief and its `## Plan`. Nothing run; a reading of sources, documents and code. Not merged (the brief).

## Sources re-fetched (2026-12-21 20:23–20:40 UTC)

| # | fetched from | sha256 prefix | quotes |
| --- | --- | --- | --- |
| S1 | arxiv.org/pdf/2411.19586 | `c1c43e964068` | all 7 verbatim (whitespace and hyphenation normalised); Table 1 "1.7B+", "59.1%" present |
| S2 | the last author's page, `tianyin.github.io/pub/cellular_reliability.pdf` (ACM's PDF: 403) | `459c9023550d` | all 6 verbatim; 70,965,549 users, Jan.–Aug. 2020, 34 models |
| S3 | dl.ifip.org PDF, IEEE, unpaywall, Semantic Scholar | — | **not readable here either**: dl.ifip.org 403 (curl and fetch), no open copy, abstract elided by the publisher |
| S4 | ETSI TS 123 501 V16.6.0 PDF | `224bf9a8ff47` | both verbatim, §5.6.9 |
| S5 | rfc-editor.org RFC 9308 text | `ebe07ab0c29b` | both verbatim, §3.2 |
| S6 | developer.android.com `NetworkCapabilities` | — | verbatim; `NET_CAPABILITY_NOT_SUSPENDED` API 28, `TRANSPORT_SATELLITE` API 35: true |
| S7 | support.apple.com/en-us/102002 (by a fetch tool; curl 429) | — | the four phrases as quoted; published 2024-09-25; no duration but "several seconds" (twice: 802.1X, and an 802.11k scan) |
| S8 | search index only (ACM abstract elided) | — | consistent with the file's "within a few minutes", still unread in full |

**Held**: every arithmetic step (42.5 a device a day; 67.6 a smartphone a day; 33/243 = 0.136 a day; 0.0085 an hour;
1.265 × 1.6–2.7 s = 2.0–3.4 s; 1.265 × 0.25–0.65 = 0.32–0.82 s; 4.2 × 43–90 ms = 0.18–0.38 s; 0.16 × 0.4–1 s); every wait
against `claude/network-change-theory:docs/transport/evidence/network-change.md` §4 (1.6–2.7 s, 1.7–3.0 s at its line 145,
0.25–0.65 s with `L` 5.38–5.52 s, 0.29–0.63 s, 44–49 ms, `D_fade` no band, 0.1–0.3 s at its line 14); S1's 95% ≤ ≈90 ms
(Figure 8: "95th: 92ms"). The labels are used as the head defines them. The brief's deliverables are all present (ranked
table, top cases, team questions, no frequency without a named source).

## Blockers

**B1. Rank 3's interruption is the mean of a distribution the source calls highly skewed; its typical case is under 30 s.**
S2, beside the quoted 188 s: "In detail, the duration distribution is highly skewed—while 70.8% cellular failures last for
less than 30 seconds, the maximum duration can reach 91,770 seconds (= 25.5 hours). Closer examination reveals that such
long-duration failures typically occur in remote regions". The file omits this. So: §3's interruption cell ("mean 188 s"),
the cost table's "≈1.6 s on average" (0.0085 × 188 s, dominated by multi-hour failures in remote regions), the answer-in-short
("minutes long") and the plain words ("rare for a given phone, but minutes long") all describe the tail as the case. Under
the source's own split, most failures are shorter than the 30 s idle timeout and longer than the 3 s stall: the window where a
needless re-dial costs the reader a session that would have survived, which moves the client's part of rank 3 and the shape
of §4 item 3. The counts are skewed the same way (Figure 3: one phone 198,228 failures; "Mean=33"), so "≈0.14 a day a phone"
is a mean over a long tail too. *Fix*: quote the 70.8% and the remote-regions sentence; give the interruption as "70.8% under
30 s, mean 188 s, max 25.5 h"; drop the mean-based cost or show it with the tail named; rewrite §4 item 3 and the plain words
on the < 30 s case. (*Derived*, not in the file: Data_Stall is 94% of the duration and Android's detector needs a minute of
silence, so the short failures are mostly `Data_Setup_Error` / `Out_of_Service`; say which the 70.8% are only if the
paper says.)

**B2. The top two ranks rest on a rate that neither the author nor this review could read.** S3 refused both sessions; the
file's 2.53 an hour is a search excerpt, not a verbatim quote of the paper (CLAUDE.md: sources quoted verbatim), and what it
counts is not known (a search summary today says "counting both automatic and manual changes"; also unread). The file labels
it honestly, but the ranking, the cost table and the plain words ("about once an hour each way") carry it as the number.
*Fix*: find a second, readable source for Wi-Fi/cellular switch rates (a measurement study or an OS vendor's or operator's
published figure); if none, rank 1 and 2 by mechanism and wait only, take the 1.3 an hour out of the table, the cost table
and the plain words (keep it in §2 as an unread excerpt), and add a line under §5 asking the owner to fetch the PDF.

## Major

**M1. Rank 5's long tail is 2G's, and 2G is under 0.001% of handovers.** S1 Table 2: 4G/5G-NSA to 3G 5.86% of all, to 2G
"< 0.001", for smartphones 5.84 and "< 0.001". The ">3.8 s" tail is 2G's; 3G's 95th is 1087 ms (Figure 8). So "a fill
crossing a >3 s one fires the 3 s stall" (rank 5, *theory*) has no sourced case behind it, "the same rule covers rank 5"
(§4 item 3) falls, and the cost row's "tail >3.8 s" should go. Rate per smartphone: 5.84% × 1.7B / (0.591 × 40M) ≈ 4.2 a day
(*derived*), not 2.5 a device. Rank 5 becomes "down to 3G: median 412 ms, 95th 1.09 s, no re-dial", near rank 4.

**M2. The idle-timeout claims about a reading pause are contradicted by a measurement on the same branch.**
`docs/adr/transport-idle-sessions.md` §What a real Chromium does (*measured*, headless Chromium 141, loopback): Chromium sends a
keep-alive "on Chromium's 15 s timer, and it restarts the idle timer at **both** ends"; a session with an open bidi stream
survived 180 s of silence. So rank 6 ("a reader idle ≥30 s has likely lost the session to the idle timeout first") and §5's
fourth bullet ("past 30 s of silence the session ends on the idle timeout and a NAT may rebind") are wrong for Chromium with
the product's open stream; a 15 s ping also keeps a 30 s NAT binding fresh (*theory*). The 30 s timeout still ends a session
through an outage (rank 3), where no ping arrives. *Fix*: correct both, cite the ADR, keep its own caveat ("Do not lean on
the 15 s").

## Minor

* **m1.** Rank 4's "if 94% of 1.7B are smartphones'" reads the 94% *horizontal* share as the smartphone share. Table 2 gives the
  smartphone share directly: 94.12% (88.28 intra 4G/5G-NSA + 5.84 to 3G). Same number, the right quote; same-technology
  handovers per smartphone are 88.28% → ≈63 a day (*derived*). Note Table 2 counts handovers "taking as a reference the
  behavior of devices connected to 4G/5G-NSA".
* **m2.** Rank 3's "address changes? no (S6)": S6 covers a *suspended* network. S2's failures include `Data_Setup_Error` (a
  data connection that failed to set up; its top codes include SIGNAL_LOST, NO_SERVICE) where the old data connection is
  gone and a new one may bring a new address. Say "no while suspended (S6); maybe after a teardown (*theory*)".
* **m3.** Rank 6 merges network-change.md §4's two carrier rows, *NAT rebinding* (survived) and *a carrier renewing the
  device's address* (as Wi-Fi lost, no OS event, *theory*). S8's "different addresses within a few minutes" does not say
  which; the client's part differs (none against a full re-dial with no OS signal). Split the row or say it is unknown.

## Nits

* n1. Jan.–Aug. 2020 is 244 days (a leap year), not 243; the rate is unchanged to two figures.
* n2. The cost table divides S1's and S2's daily rates by 16 waking hours but takes S3's hourly rate as an hour of use; if S3
  averages over whole days the two are on different bases. Say so in the table's head.
* n3. A median smartphone visits 22 sectors a day while the derived mean is ≈63–68 handovers a day: a skewed mean or
  back-and-forth handovers; one clause.

## Ranking re-derived (by this review, from the checked numbers; *derived*)

Rate × the client's part, as the file's rule: 1 and 2 stay first by the wait a client can change per event (1.6–2.7 s and
0.25–0.65 s, measured), whatever their rate, so B2 changes their numbers, not their place. Rank 3 stays third and rises in
weight once its < 30 s majority is counted (B1): a client that does not re-dial in vain can keep the session through most of
them. Ranks 4 and 5 both fall to "the network's only" (M1). Rank 6's client part is near none (M2). The file's order holds;
its numbers for ranks 1–3 and 5, and the reason for rank 3, do not.

## Verdict

Two blockers (B1, B2), two majors, three minors, three nits. Fix rows appended to the queue file; PR 594 not merged.
