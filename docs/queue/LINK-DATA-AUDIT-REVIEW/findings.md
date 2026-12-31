# LINK-DATA-AUDIT, reviewed blind

*2026-12-31, by a session that wrote none of the work. Reviewed: `docs/queue/LINK-DATA-AUDIT/page.md` (ledger
`33d80f4e69`) and PR 1106, `claude/link-data-audit` at `eb56ede9d5` into `claude/release-v0`. Research and arithmetic
only; nothing timed on any rig, device or site.*

**Verdict: holds.** No blocker; four minors (doc wording or scope), for the row that gathers minors. Nothing merged.

## What was checked, and how

* **Pins.** Both 2026 Q3 Ookla parquets fetched again from `sources.tsv`'s URLs: SHA-256 equal to `SHA256SUMS` at
  `e0dd6d4f` (mobile `a91d8cba…`, fixed `989168fd…`). M-Lab's statistics API: 2024 200, 2025 and 2026 404 (US), as
  the page says.
* **Rows.** `joint.py`, `wneeded.py`, `cond.py` from the ledger rerun on those files (numpy, pyarrow 27.0.0):
  each output byte-identical to the pushed `out-*.txt` (SHA-256 `4448e148…`, `656b9bb5…`, `922d2ace…`).
* **Every figure traced.** Each number of the page's §§1–5 and of PR 1106's §Audited and table rows was found in an
  `out-*.txt` line, or recomputed (W table: all 16 cells and 8 cover figures; the 4 MiB ranges 96–99, 81–91, 55–79;
  the queues per region; 2.7 % against 1 %; 309 × 52 ms = 2.0 MB; 92 − 38 = 54 and 92 − 20 = 72 ms; 825 − 26 ms; the
  4 MiB cap at 150 ms, (4 MiB − 128 KB) × 8 / 175 ms = 186 Mbit/s, and 2 MiB's 90). One figure is in no row: m1.
* **Quotes.** Re-found verbatim, typographic apostrophes aside: Ookla's README at `71a1575a` (all three), Ookla's
  methodology guide ("Last Updated | October 15, 2025", all four phrases), M-Lab's blog ("How fast is my Internet?",
  2019-03-26), MacMillan et al. arXiv 2205.12376v2 (both quotes; "decreases to 90% of the link capacity at only
  100 ms, further degrades to 83% at 200 ms"; "0–5% higher than NDT7 is 73.8%"), Ray et al. arXiv 2511.19213v2.
* **Labels.** S, M, D, T as the page defines them; the per-test bracket is marked theory and low confidence.
* **Scope.** The PR changes `link-conditions.md`, one bullet of `transport/design.md` and the line doc only; CI on
  `eb56ede9d5`: gate (product), gate-passed, parts, deploy all success.

## Minors

* **m1, a figure in no row.** "30 % of tests under 20 Mbit/s" (cellular) and "19 % against 4.5 %" (Wi-Fi) for
  single-test tiles are printed by no pushed script. Recomputed here from the parquets: 0.299 and 0.189, so the
  figures are right; `joint.py` should print the line.
* **m2, one sentence false as written.** Page §5: "for a far one no W ≤ 8 MiB fills 90 % of Wi-Fi links". At
  + 100 ms, 8 MiB covers 91.4 % of world Wi-Fi tests and 91.3 % of Europe's box (`out-wneeded.txt`); it is true of the
  US (71.8 %) and Spain (87.7 %). The owner's prose ("no window up to 8 MiB is enough for the fastest Wi-Fi") stands.
  No decision rests on it.
* **m3, the one-flow correction's scope unstated.** MacMillan et al.'s 90 % and 83 % are lab runs on a 100 Mbit/s
  link with "Both the server and client use the TCP BBR congestion control algorithm unless otherwise stated", no loss,
  ~10 s tests. The ~0.8–1.0 × holds for the server's default (`bbr`), not for the Cubic arm on a lossy radio, and a
  minutes-long session should read at or above it (theory). `link-conditions.md` §Audited should say BBR, no loss.
* **m4, places with a corrected figure that §5 does not list** (the rule *A new figure reaches the old choices*;
  page §5 says `docs/client` carries none):
  `docs/client/evidence/what-a-view-asks-for.md:97` and `docs/adr/asking-policy.md:97` ("cellular (p10 18)"),
  `docs/transport/transport-conclusions.md:24` ("20 Mbit is the slow tail"; "one stream to an off-net server at
  27–85 Mbit/s") and `:1020` ("the cellular p10: 18 Mbit/s, 52 ms, 725 ms", the pairing §2 retracts), as on
  `claude/release-v0`. Each states a link figure beside a choice that does not rest on its value ("moves every time but
  not the order of preference"; the model's four links), so none moves a decision; each wants the audit's value or a
  pointer to §Audited.

## For the owner, in plain words

The audit is sound. Its data are the files it says, its scripts give exactly its numbers, and its quotes are in its
sources. Its conclusions — that the medians are fine for one reader, that the slowest readers are slower than the old
page said, and that the server's distance is what sizes the send window — follow from those numbers. Four small things
need tidying: one figure was computed but not saved with the others (it is right); one sentence about far servers
overstates (8 MiB covers just over 90 % of Wi-Fi tests worldwide at 100 ms extra, not under); the paper behind "one
connection gets nine tenths" tested the same controller our server uses, which should be said; and four older pages
still quote the old slow-tail figure. None changes a decision.
