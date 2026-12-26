# WIRELESS-COMPUTER-QUIC-FIX-REVIEW: findings

*Blind review, 2026-12-26, of `claude/wireless-computer-quic` at `e7e06bffe` (PR 898): the fix `fa36b190f` against
`docs/queue/WIRELESS-COMPUTER-QUIC-REVIEW/findings.md` (B1, M1, m1 to m4), and the merge of `claude/release-v0`
(`2c2fc1849`). Read by a session that wrote none of it. Sources re-read at the page's versions: Zhang et al., WWW '24
(arXiv 2310.09423, the PDF, fetched 2026-12-26, text by `pdftotext`); quinn-udp 0.5.16 and quinn-proto 0.11.19 (their
`.crate` files from crates.io); QUICHE `132bfd90ea37` (`quic_session.cc`, googlesource `?format=TEXT`; Chromium
158.0.8127.88's `DEPS` names `quiche.git`); `docs/transport/evidence/fast-link.md` §7 on the branch.*

**Verdict: ready to merge: `claude/wireless-computer-quic`, `e7e06bffe`.** No blocker, no major; two minors, neither
asks a fix row.

## Closed as the findings ask

* **B1 closed.** Every quote matches the PDF word for word: the abstract's "… up to 45.2% compared to the TCP+TLS+HTTP/2
  counterpart"; §1 "When the bandwidth reaches 1 Gbps, QUIC becomes 45.2% slower than HTTP/2"; §3.2 "7-16% and 8-12%
  lower, respectively, compared to cURL with HTTP/2"; §3.3 "barely hit 478 Mbps" and "approaches 100% CPU usage when the
  throughput is only 200 Mbps"; §3.1 "Intel Core i7-6700", "Both machines run Ubuntu 18.04", OpenLiteSpeed on LSQUIC,
  "a 1-Gbps Ethernet"; §5.1 "Client OS. We repeat … on Mac OS and Windows for the receiver, and observe similar
  results". The section numbers are right. *Derived*, recomputed: 478 ÷ 0.548 = 872; 0.84 × 872 = 732, 0.93 × 1 000 = 930;
  ÷ 478 = ×1.53–1.95. Labelled derived and "a size, not a measurement". §3.2 c, §6 (corrected in place with its date),
  §8 and `design.md` §Open 7 all changed; the plain prose no longer says browsers lose 45 % "for that reason".
* **M1 closed.** `windows.rs` 128 reads as quoted; §3.1 c, §3.2 c, §6, §7 ("URO turned on") and `design.md` say opt-in.
* **m1 closed.** `connection/spaces.rs` 651 `ack_eliciting_threshold: 1`, 618 the quoted sentence; `transport_parameters.rs`
  60 `max_ack_delay … = 25`.
* **m2 closed.** QUICHE `quic_session.cc` 233–236: `SetMinAckDelayDraft10Ms` only under `kAFIA`; the Chromium 141 cite gone.
* **m3 closed.** `fast-link.md` §7 lines 258 and 260 hold both quoted phrases; the 1 Gbit/s cell is "≤ 0.48 (measured)";
  0.17–0.34 recomputed from `quic.md` §6 N1 (2.05 ÷ 12.43, 2.16 ÷ 6.36), both in that one run.
* **m4 closed.** `claude/release-v0` (`2c2fc1849`) is merged; the branch differs from it in three files only
  (`docs/lines/native.md`, `docs/native/design.md`, the page). `docs/lines/native.md` is 12 265 bytes; the trim shortens
  link labels and wording, every entry and link target kept.

## Nothing else changed

`048c515a2..fa36b190f` touches the page and `design.md` only, every hunk one of the findings. Gate doc steps on
`e7e06bffe`, run here: line docs within 12 288 bytes; `check_links.py` 3 unresolved, the base's same 3;
`check_links_test.py` OK. Not run here: the rest of the gate (a docs-only change). CI on `e7e06bffe`, read: gate (product),
parts, deploy and gate-passed, success.

## Minors

* **n1.** Issue quinn-rs/quinn#2041 could not be read from this session (HTTP 403 at the proxy). Its title, date, the
  three phrases and "still open" are therefore not checked here; the page already marks them an excerpt, not quoted
  whole. Nothing in the verdict rests on them: the default-off itself is read in `windows.rs` 128.
* **n2.** `design.md` §Open 7 keeps "One mechanism passes the bar on paper" beside "which sizes neither today's Chrome
  nor that path"; §6 says "above the bar on paper". With the paper no longer sizing the Windows and macOS path, "named,
  unsized; the cell decides" is the claim the sources carry. Wording only; take it with the cell's result.
