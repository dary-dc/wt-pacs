# CONTROLLERS-BY-THEIR-SPEC-FIX: notes for the fix review

Theory only, nothing timed; `claude/controllers-by-spec` at `c83313226` (PR 941). Sources refetched 2026-12-26, SHA-256
prefixes as the page's: RFC 9406 `43e3ddc1d344`, RFC 9438 `baa4dd77295e`, RFC 9002 `3a8a54eea1ad`, draft-ietf-ccwg-bbr-07
`addbcf4b687b`, Copa NSDI 2018 `95de571ee90a`.

* **B1.** `CAP = min(CREDIT_CONN, SEND_WINDOW)` = 10 MB; every buffer here is below it, so the buffer binds on all three
  links. The review's table reproduces exactly (914 · 770, 1 710 · 888, 327 · 259 ms; 500–725 · 350–725 ms).
* **B2, one step past the review.** The review says CSS's exit leaves ≥ 66 ms and the window "then grows on, to the same
  cap": true, but with K = 0 and C = 0.4 segments/s³ that climb takes 23–24 s of window-limited sending at the median
  (12–13 s p10, 20–21 s Wi-Fi), longer than the 2.7 s fill. So during the fill CUBIC with HyStart++ stands CSS's
  66–157 ms (the upper end: the rise first seen up to a doubling later), and a jump during it waits 255–346 ms, not
  914. The page says so, labelled (D) and theory; NewReno (RFC 9002, no HyStart++) keeps the buffer's top.
* **B3.** `inflight_too_high` is the review's `slide.py` as a function; same seed, same numbers (0.237/0.362 etc.).
  Rate given up beyond the loss: at most P(cut) × Headroom, 5.0–6.1 % at 1 % (D, an upper bound).
* **m1.** `mutants.txt`: 33 mutants of `controllers.py`, the review's seven among them, each fails `check()`.
* **Gate.** `scripts/gate.sh --quick --no-browser` stops at its prerequisites here (no built WASM client); not built,
  by the procedure. Run here instead: `check_links.py` (3 unresolved, all outside this PR, as the review found),
  `comment_budget.sh` ok, line docs ≤ 12 288 B on the tree merged onto `claude/release-v0` (no conflict). CI on PR 941.
