# DOCS-MOBILE-FIRST-REVIEW: findings (2026-12-24)

Blind review of PR 824, `claude/docs-mobile-first` `ebe1af994` against `claude/release-v0` `c5089e005`. Docs only; nothing measured.

## The brief's test: a new agent reading `README.md` and `CLAUDE.md` only

* `CLAUDE.md` line 4, verbatim: "Phones come first, computers second: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) §The product."
  An agent reads this first (`CLAUDE.md` is loaded into every session), so it answers **phones first**, unambiguously.
* `README.md` (unchanged by the PR) §Purpose, verbatim: "open a breast DBT or ultrasound study in a web browser — on a phone over
  unreliable wireless as well as on a workstation". It names the phone first but states no order; nothing in `README.md` says
  computers first. Its run sections are the Android phone's and the laptop's. Read alone it does not answer the question; it does
  not contradict `CLAUDE.md`.
* Verdict: from the two files together, phones first. Holds.

## Checked

* `docs/ARCHITECTURE.md`: the new paragraph sits under `## The product` (the last `##` heading above line 412), dated, the owner's,
  the iPhone *not confirmed*, the direction marked open. The `CLAUDE.md` pointer resolves.
* Search on the branch's tree, `grep -rniE "desktop[- ]first|computers? first|phones? (last|second)|first target|phones are the goal|phones? (later|after)" --include=*.md --include=*.html . | grep -v ^./docs/queue`:
  every hit is a corrected line (`docs/native/README.md` 63–65, 177, 245; `docs/native/quic.md` 6), dated history
  (`docs/av1/queue.md` 226, 2759, 2840, 2848; `docs/reviews/experiments-off.md` 46) or unrelated (`docs/design/client.md` 241,
  "a phone later" is a measurement owed, not an order). No current page left saying computers first.
* `scripts/check_links.py` on the branch: 3 unresolved, the same three in `docs/av1/queue.md` and `docs/cloud-queue.md`, none from this PR.
* Merged `--no-ff` in a scratch tree onto `claude/release-v0` `c5089e005`: no conflict; every line doc within 12 288 bytes
  (`docs/lines/native.md` 11 563). Gate not run: no code, no comment-budget file touched; not merged, so not required.
* The Result's item (4a) quote is at its source: `docs/native/evidence/app-shell-options.md` line 50–51, "It is the only shell found
  whose official pages name both phones and computers"; APP-SHELL-PHONE-FIRST and its review are appended in the queue file.
* Nothing outside the brief changed (5 files, +20 −9).

## Minors (wording; none blocks; for the row that gathers minors)

* **m1.** `README.md` §Purpose states no order. One clause there ("phones first, computers second, `docs/ARCHITECTURE.md` §The
  product") would let a reader of `README.md` alone answer. The brief's plan did not ask for it.
* **m2.** `docs/ARCHITECTURE.md` "Pages written before 2026-12-24 that put computers first are corrected where they said it"
  overclaims: dated history (`docs/av1/queue.md`, `docs/reviews/experiments-off.md`) is left as written, by the brief's own rule.
  "Current pages" would be exact.

No blocker. Ready to merge: `claude/docs-mobile-first`, `ebe1af994`.
