# RULED-OUT-RECHECK-REVIEW: findings

*2026-12-23, a blind review (this session wrote none of `docs/queue/RULED-OUT-RECHECK/`). A reading: nothing run or
fetched. Read against the tree the page read, `claude/release-v0` `2e57ee97a`, the two branch files it names
(`claude/app-frameworks`, `claude/native-parts-survey` tips), and `claude/work-ledger` at `c5934fc21`.*

**Verdict: no blocker.** Ten sampled entries quote their sources verbatim and their verdicts stand; the entries that
drive the four appended rows (N36, R114, R143, N9/N10) were read too and stand; the misses found are options the page
would mark *unclear*, so none changes a row. Four minors, below. Not merged: the work is on the ledger.

## 1 · The sample (two per area, `random.Random(20261223).sample`, area order native, client, decode, adr, queue)

| id | quote at its source | goal, kind, verdict |
| --- | --- | --- |
| N86 TAILDUP | verbatim, `transport/transport-conclusions.md`:2551 | right; *unclear* fair (one reopen condition met under `bbr`) |
| N71 `cubic-restart` default | verbatim, `transport/design.md`:50; the 9-of-10 at :99, :169 | right |
| C65 ranked streams under `bbr` | verbatim across a line break, `client/evidence/ask-model.md`:1284–1285 | right |
| C9 `congestionControl: "low-latency"` | verbatim, `CLIENTS.md`:72–75 | right; "no version given" is accurate |
| D72 INITIALREPLY | verbatim (bold dropped), `av1/queue.md`:288; :4265–4270 | right; the decision was the owner's choice of the 100 ms initial RTT over a near-tie (:4265–4270), so "J (owner) on M" would be closer than "M", not a change of verdict |
| D94 SQLite as a separate index | verbatim, `ingest/pacs-receive-design.md`:540–541 | **m2**: the source is conditional and undecided |
| R27 k > 3 strips | verbatim but for italics, `adr/resolution-fitting-for-large-frames.md`:316 (and :260, :346) | **m3**: kind C for a test host's core count |
| R26 tiles below 1 MP | verbatim, same file :314 | right |
| Q16 archive tags | verbatim, `queue-2026-11-30.md`:57 | right |
| Q22 far jumps out of scope | verbatim, `queue-2026-11-30.md`:254 | right |

Beyond the sample, the entries behind the appended rows: N36's quote is verbatim at `native/evidence/candidate-discovery.md`:165
(the page cites :192, the summary row; both hold) and is labelled *theory* there, as the page's §2 keeps; R143's
"absent in Chrome" at `ARCHITECTURE.md`:1987 against `decode/engines.md`:105 ("present on 160.0.8173.0"); R114 at
`ARCHITECTURE.md`:1644; N9/N10 "no Linux" at `native/README.md`:176. All stand.

## 2 · Missed options

*Method.* `grep -rniE "ruled out|rejected|not adopted|dropped|shelved|set aside|not carried|dominated|paused|abandoned|withdrawn|eliminated|excluded"`
over `docs/` at `2e57ee97a`: 1 054 lines. Files with hits that no table cites: about 60, most of them only "a dropped
visit" (the relay's guard) or a cause ruled out, not an option; the hits in the transport and client evidence files,
`ingest/`, `cloud-queue.md` and `lines/proposals.md` were read. Every line with a bold or "not adopted" ruling that no
table cites within two lines (about 40) was read and its option looked for under other words. The two branch files'
eliminations (`app-frameworks.md`:58, :231; `native-parts.md`:24, :74, :140, :192) are all in the list (N13–N22).
Found missing:

* **m4 (a)** The reconstruction digest and coding error written at the ingest (I2): "+48 to +60 % of the ingest's
  time, against a bar of 10 %", not adopted "by its own rule" (`client/evidence/integrity-model.md`:222, :229;
  `lines/proposals.md`:27). Measured on the lab's ingest host; for the ingest, not the reader; would read *still holds*.
* **m4 (b)** The HTJ2K WASM decoder's CPU levers "tried before … and are not repeated": build flags, a newer
  emscripten, LTO, `wasm-opt`, Wasm exceptions, decoder reuse (`decode/README.md`:1186–1188; `-fwasm-exceptions` "not
  adopted", `cloud-queue.md`:193). Only relaxed SIMD (D34) is listed. Measured on the container's x86 CPU; a phone's
  ARM WASM was not timed, so *unclear*.
* **m4 (c)** The lossless layered AV1 shape for fluoroscopy and ultrasound, "not adopted (owner, 2026-10-04)" on
  "Container numbers, not a phone's", and "A shape with a keyframe every 8 frames … not run" (`av1/README.md`:1455–1466).
  It is the evidence behind Q2/C30's "no reduced-resolution picture", which cites other lines; *unclear*, and
  RULED-OUT-CORRECTIONS already corrects Q2/C30's line.

None is *no longer holds*, so by the page's own rule (§3: no row for the unclear) none earns a row; (b) and (c) are
phone questions for PHONE-OWED-CELLS to sort with the rest of §3.

## 3 · The page

* **m1** §1's count: R155's reason quotes "max |Δ| +5", whose unescaped pipes split its table row, so it is dropped
  from a count by column. Its verdict is *unclear*: the ADR area is 104 / **59** / 10 = 173, and the total **188**
  unclear (309 + 188 + 40 = 537; the page's 309 + 187 + 40 = 536). Kinds recount to the page's 219 / 193 / 107 / 16.
* **m2** D94 reads "ruled out", "still holds: yes"; the source is "If separate from day one, SQLite is excluded …
  The owner did not decide on 10-28": conditional and open. Whether the index's placement was decided since was not
  checked here.
* **m3** R27's kind is "C (host: 4 cores)": a test host's limit, not a sourced constraint on the design, and under the
  frame's "only the first eliminates" a C would read as eliminating. Its status (deferred) and verdict (unclear) are
  right; the kind should be M (the fixture's limit). It is the only "C (host…" entry.
* The four rows of §5 and their reviews are in `docs/queue-measure-2026-12-22.md` (RULED-OUT-CORRECTIONS,
  DATA-CHANNEL-SWITCH, QUIC-PART-LEVERS, PHONE-OWED-CELLS), each naming the entries §2 gives. The frame (§4, lines
  79–90) is under half a page; its two cases and the advocate are there, as the brief asks.

All four minors are wording or counts in a queue page: by the file's rule, minors for the row that gathers them, no fix
row.

## 4 · For the owner, in plain words

I checked ten entries picked at random from the list of 537 options set aside, two from each area, against the
documents they quote: every quote is really there, and every judgement of whether it still holds is fair. I also
checked the entries that started the four new rows: they hold up. I then searched the documents for options set aside
that the list missed, and found three — a check at ingest that was too slow, some decoder build tweaks tried once on a
desktop, and an early layered-video shape you set aside in October on desktop numbers. None of them changes anything
queued: they are the "worth a look on the phone" kind. The page's headline count is off by one (188 unclear, not 187),
and two entries are labelled slightly wrong. Nothing here needs a decision from you beyond those the page already asks.
