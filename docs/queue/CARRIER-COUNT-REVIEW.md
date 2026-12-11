state: done
started: 2026-12-11 14:59 UTC
heartbeat: 2026-12-11 15:02 UTC
by: JBXu9EVT
outputs: this file; docs/queue/CARRIER-COUNT-REVIEW/ (quotes.py and quotes-out.txt: every quote of bbr-cost.md §6 against sources this review fetched; visit_ratio.py and visit_ratio-out.txt: lost bytes over each visit's own bytes from the raw rows; sources.txt: the lines read and the clauses not on the page); nothing on claude/bbr-cost changed; no fix row appended (no blocker)
## Resume
2026-12-11 15:02 UTC: done. No blocker; two majors (M1 a requirement the page leaves out, M2 the bill ratio's base), three minors, two nits. Nothing left.
2026-12-11 14:59 UTC: claimed.

## What was checked, and how

Blind to CARRIER-COUNT's reasoning: its page section (`claude/bbr-cost` `a22d0bf4a`, `docs/transport/bbr-cost.md` §6, §2's
correction, the fixtures line; `docs/lines/transport.md`'s added line) read against sources this review fetched itself
(`sources.txt`): the seven Release 19 TSs from ETSI, RFC 9000 and 9001, and the three papers. Each TS was searched for
every sentence on how a volume is counted, not only the lines quoted.

* **Quotes**: all 3GPP and RFC quotes verbatim at the clause cited (`quotes-out.txt`, whitespace joined); TS 23.501
  §5.8.2.20, 23.502 §4.4.4, 29.244 §5.2.2.2.1, 37.340 §10.11.1, 38.323 §5.3, 32.255 §5.1.10, RFC 9000 §12.3 and §13.3,
  RFC 9001 §5.4 confirmed as the quotes' clauses. The papers' quotes verbatim but one (m2); Sprout's on p. 460; Peng's
  Table 1 (6.0 MB seen, 1.46 MB received, 4.54 MB gap, 800 kbit/s, one minute, -109 dBm) as the page gives it.
* **The derived bill** re-done from the raw rows (RANKED-LEVERS `rows-levers-1210.jsonl` on `claude/ranked-deep-cause`,
  RANKED-ADOPT `rows.jsonl` on `claude/ranked-adopt`, LOSS form, blown = 1 MB lost or more): `visit_ratio-out.txt`.
* **Labels and reach**: each "source", "theory", "derived" against what the cited text says.

## Findings

**No blocker.** The section's conclusion (a byte the base station drops after the core gateway counted it is billed, and a
QUIC resend is billed again) is supported by TS 23.502 §4.4.4 NOTE 2, the counting rule at the UPF, and Peng et al.'s
measurement; the page labels where it rests on theory.

**M1 (major): the charging specs' own requirement is left out, and §6.1's "from the sources" outruns them.** Both TSs state,
as a high-level requirement, that the counted volume reflects delivery: TS 32.251 §5.1 item 2, "The data volumes shall
reflect the data as delivered to and from the user"; TS 32.255, "The data volumes shall reflect the data as delivered to and
forwarded from the user" (`sources.txt`). The page quotes only the counting point (the UPF, the P-GW) and concludes "from the
sources: a downlink byte that reaches the core gateway is counted, whether or not the base station later delivers it". The
sources say where counting happens and, in NOTE 2, that the one correction does not reach the radio network; they also say
the count *shall* reflect delivery. The fix: quote the requirement, say the counting point falls short of it for RAN drops
(NOTE 2 admits the gap), and label the conclusion "source for the counting point and the gap; measured once, on 3G, that the
gap is billed" rather than plain source. The direction of §6 is unchanged.

**M2 (major): the bill ratio is taken against the whole series, not the visit, and "upper" is backwards.** §6.4 divides a
blown visit's 4.2–19.8 MB lost by `dbts_b1`'s 23.2 MB (×1.2–1.9) and calls it "an upper ratio for a visit that fetches less
than the whole series". No visit in the rows fetches the series: their frame bytes are 11.0–19.4 MB. Lost over the visit's
own bytes is 0.22–1.08 (**derived** from the rows, `visit_ratio-out.txt`: AB 0.217–1.082, PB 0.323–0.927, ADOPT's A
0.438–1.074), so a blown visit bills ×1.2–2.1 of what it fetched, and the series ratio is the *lower* one. Calm visits lose
0.5–3.8 % of their own bytes (AB 0.6–1.7 %, PB 0.8–1.1 %, ADOPT's A 0.5–3.8 %), not "under 1.2 %". The plain-words "a
visit that should cost 23 MB could cost up to about 43 MB" should read per the visit (e.g. one fetching 15 MB billed ~31 MB).
`udp_tx_bytes` over frame bytes is not used: calm visits show 0.11–1.06, so the server's frame byte count is not what one
visit puts on the wire (abandoned streams), and the ratio above rests on lost bytes only.

**m1 (minor): the 4G quote's clause.** TS 32.251's "The amount of data counted in P-GW shall be based on: ..." is §5.2.1.10.1,
*IP-CAN bearer charging*, which opens "For the purpose of interoperator charging"; the subscriber's online charging repeats
the rule at §5.3.1.1. Name the clause, or quote §5.3.1.1.

**m2 (minor): Sprout's second quote drops a citation unmarked.** The source reads 'A "bufferbloated" [9] base station';
the page drops "[9]" without "[...]".

**m3 (minor): an unsourced quote.** §6.4's "sent and received", from "one large US carrier's usage FAQ ... not quoted here",
is a quote with no source a reader can check. Drop the words or the quotation marks.

**n1 (nit)**: TS 32.255 §5.2.1.4 is *Flow Based Charging (FBC)*, not "5G data connectivity charging" (the TS's subject);
QBC repeats the rule (TS 32.255, "The amount of data counted for the QoS Flow shall be the user plane payload at the UPF").
**n2 (nit)**: Go et al. measured 22 March to 29 April 2013 (published February 2014); "2013-14" reads as two years of data.

## Result

1. **No blocker**: CARRIER-COUNT stays done; no fix row appended. Its conclusion holds on the sources and one measurement.
2. **M1**: the TSs require volumes to "reflect the data as delivered to ... the user"; the page omits it and calls its
   conclusion plain "source". **M2**: the bill ratio divides by the series, not the visit; per visit, blown ones bill
   ×1.2–2.1 of what they fetched (derived from the rows), calm ones lose up to 3.8 %, and "upper" should be "lower".
3. **m1-m3, n1, n2** as above; every other quote verbatim at its clause.
4. **Fixtures and limits**: as CARRIER-COUNT's: Release 19 texts (what the system may do, not what operators deploy), one
   3G measurement (2012), one TCP-accounting survey (2013); the ratios from RANKED-LEVERS (5 rounds, 15 visits an arm on LOSS)
   and RANKED-ADOPT (20 visits an arm), `dbts_b1-q8-g8`, the relay's LOSS form on one 4-vCPU container, headless Chromium.
   This review ran no visit; nothing on the host or a phone.
5. **Owner**: nothing to decide. The two majors are the coordinator's to queue as a fix or fold into BBR-COST's next round.

*For the owner, in plain words*: the research holds up. I fetched every standard and paper again and every quotation is
where it says it is. Two things should be corrected. First, the same charging standards that say data is weighed at the
core gateway also say the weighed amount *should* match what the user actually received; the page leaves that sentence out.
It does not overturn the conclusion, since the standard itself admits its correction does not cover data the radio mast
drops, and a 3G study measured exactly that gap, but the page should show both sides. Second, the "up to ×1.9" figure
divides the lost data by the whole volume's size, while each test visit fetched only part of it; measured against what each
visit actually fetched, a bad visit cost up to about twice its own data, and even good visits lost up to about 4 %.
