state: done
started: 2026-12-22 17:53 UTC
heartbeat: 2026-12-22 18:04 UTC
by: 9Lv2dwPT
outputs: claude/phone-controller-cell daec7367f, PR 653; page ledger 7e71ee8c4

## Resume

2026-12-22 18:02 UTC: page's Sitting C pushed at ledger 7e71ee8c4 (pre-registration; its commit authored by the session's default identity, not rewritten); tools dc86a6f40; next: m1-m3 note on the page, line doc, draft PR into claude/release-v0, done
2026-12-22 18:00 UTC: tools pushed at 28ffd743b (cell C, controllers.py, m1-m3, tests + mutants); next: README §Cell C, the page's Sitting C (theory, rule, commands), dry run on desktop, line doc, PR
2026-12-22 17:57 UTC: branch claude/phone-controller-cell at release-v0 524e57ed0; next: cell C in lab/phone/viewer_cells.py (origins = controllers), lab/phone/controllers.py (path-row join, rule), m1-m3, then the page's Sitting C
2026-12-22 17:53 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. Sitting C pre-registered on `docs/queue/PHONE-SHORT-SITTING/page.md` (ledger 7e71ee8c4, m1–m3 note da2c5ecc5), placed second by importance; tools on `claude/phone-controller-cell` daec7367f, draft PR 653 into `claude/release-v0`.
Cell: the product's viewer on `dbts_a1`'s exact series, slice 40 asked at the first picture, then the fill; three servers (B5 image) on the lab host, `bbr`, `cubic-restart`, `bbr-bound`, one origin each; 12 pairs, every order once a block of six, seeded; Wi-Fi first (no mobile data), then mobile. Measures F (fill), J (jump's wait), R (server's IP bytes sent ÷ page's received), lost ÷ sent; each candidate against `bbr` by a sign test, 10 of 12.
Theory (labelled, sourced): P1 `cubic-restart` fills faster on Wi-Fi; P2 `bbr` sends over 1.10 × what arrives, `bbr-bound` less; P3 `bbr-bound` jumps faster, `cubic-restart` slower behind a deep queue; P4 mobile fill not derived; P5 `bbr` loses ≥ 10 × Cubic's where loss is congestive.
Rule fixed: a candidate is proposed if on both links no time is slower than `bbr`'s (the owner's rule as SENT-BYTES words it), failures no more than `bbr`'s + 1, and one of F, J, R better; a fast-and-slow candidate goes to the owner.
Derived: about 90 min, at most 3.5 GB mobile; all seven sittings 13.9 GB, about 19.3 GB with reruns, under 25.
Tools: viewer_cells.py cell C; controllers.py (path rows joined by time); m1 test, m2 `issued`, m3 renamed. Tests: viewer_cells 48, controllers 5, phone_test 35 pass; 15 mutants killed; comment budget ok.
Not run: gate past its WASM prerequisite (log here), the desktop dry run, anything on a phone or the lab host. Fixtures: one cloud container, fakes only; no time measured.
Owed (B12): the lab host's TCP/UDP 4435–4436 reachable from the phone; not known. The page's first commit 7e71ee8c4 carries the session's default author (not rewritten).
For the owner: one more evening of about an hour and a half settles whether the server's sending setting should change back. It was picked on a simulated link, and your own Wi-Fi once pointed the other way. Your phone opens the same scan from three copies of the server in turn, first on Wi-Fi, then on mobile data (at most 3.5 GB), and a rule written down now decides. You need to open two more ports on the lab host first.
