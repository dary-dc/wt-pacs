state: done
started: 2026-12-26 18:23 UTC
heartbeat: 2026-12-26 18:25 UTC
by: hUNDeMtV
outputs: claude/relay-first-picture, 471d87fbf, PR 1002

## Resume

2026-12-26 18:24 UTC: B1, m1-m3 pushed at 471d87fbf on claude/relay-first-picture; next: line-doc size check in a scratch merge onto claude/page-whole-phone-kit, PR 1002 body, ledger.py done
2026-12-26 18:23 UTC: claimed. Next: the brief.

## Result

B1 and m1-m3 closed on `claude/relay-first-picture` at `471d87fbf` (PR 1002 updated), documents only, nothing run.
B1 (1): §Results adds the transport's whole share, `dial` to frame 0's last byte, (a) − (b) +2, +94, −21, +22 ms (mean +24, *derived* from `first-picture.jsonl`), and says why: (a)'s `sessionOpen` is the WebSocket's loopback `onopen`, before the relay dials, so the relay's dial and opening ask move into (a)'s segment to the last byte.
B1 (2): the theory row's "one more frame's time … about 0.12 s" struck through and corrected in place, dated: store-and-forward adds the loopback leg after the relay's last read, 25 to 46 ms (*derived*, one clock); the verdict, the reader's cost and the plain words restated on it; the slow-link line "1.21 MB at 5 MB/s is 0.24 s" withdrawn with its reason (*theory*: the first hop is paid by both arms). `page-whole-phone-cost.md` and `docs/lines/app.md` likewise.
m1: the seeded order's (b)-first in 3 of 4 rounds named in the fixtures. m2: per-arm ranges from the rows (to `dial` 621 / 143, decode 184 / 340, paint 178 / 288 ms). m3: the dry run's spread labelled *theory*.
Checked: every new number recomputed from the rows; `check_links.py` 6 unresolved before and after, none new; scratch merge onto `claude/page-whole-phone-kit` clean, line docs within 12 288 bytes. Gate not run (no change to code); CI runs none on this branch.
In plain words: the review was right that the relay's cost was over-counted. Measured like for like, the in-app path is no slower to the first picture within what four rounds can tell; the one certain cost is the 25 to 46 ms hand-over inside the phone, which does not grow on a slow network. The fix queued (forward each read as it lands) now aims at that small tail. RELAY-FIRST-PICTURE-CAUSE-FIX-REVIEW is next.
