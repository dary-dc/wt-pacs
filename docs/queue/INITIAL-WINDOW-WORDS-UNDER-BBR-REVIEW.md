state: done
started: 2026-12-25 21:23 UTC
heartbeat: 2026-12-25 21:26 UTC
by: pMZ6qmaK
outputs: claude/initial-window-words, b3362d04d, PR 915 (reviewed; ready to merge)

## Resume

2026-12-25 21:25 UTC: 2026-12-25 21:40 UTC: reviewed b3362d04d (PR 915): constants re-read from the pinned crate (checksum matches), only words changed, tuning tests 7 passed and fail under a default-Cubic mutant, CI green; no blocker. Next: ledger.py done with the result.
2026-12-25 21:23 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/initial-window-words` b3362d04d (draft PR 915 into `claude/release-v0`, whose tip f238db911 is the branch's base, so the merged tree is the branch's): no blocker.
*Source*, re-read: quinn-proto 0.11.19 from crates.io, sha256 `0e750cca…befbe`, the pin in `scripts/patch_crate.sh`; its three patches touch only `connection/`. `congestion/bbr/mod.rs:534` "initial_window: K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE,", `:648` "const K_MAX_INITIAL_CONGESTION_WINDOW: u64 = 200;", `congestion.rs:105` "const BASE_DATAGRAM_SIZE: u64 = 1200;", `cubic.rs:266` "initial_window: 14720.clamp(2 * BASE_DATAGRAM_SIZE, 10 * BASE_DATAGRAM_SIZE),": 240 000 B and 12 000 B, as the pages say. *Derived* 38 400 / 240 000 = 0.16, right.
Nothing but words: the one code line is a `///` comment on `initial_window` (one line, a `docs/` pointer); `docs/defaults.md`'s `tuning.rs:71–73` matches. *Measured* here: tuning tests 7 passed; mutant (default controller Cubic) fails `the_initial_window_is_each_controller_s_unless_the_flag_sets_it` and `the_default_controller_is_bbr`. Comment budget ok; line docs within 12 288 B (transport.md 12 213). CI green on b3362d04d: gate (product, lab, native), parts, deploy. The container's full gate not run (no wasm-pack); CI's was read.
Corrections kept as *was*, scoped to Cubic and dated, as the brief asks; no flag moved.
Minors (doc wording, for the row that gathers them; no fix row): m1 `docs/lines/transport.md`:34, the line doc's own diagram, still says "Each session: bbr, initial window 12 000 B" — wrong under `bbr`, contrary to the Result's "nothing else states a current default wrongly". m2 `docs/native/evidence/reconnect-only-cases.md` §3 (12-24) derives the redial's ~0.3 s from "quinn's 12 000 B initial window"; under `bbr`'s 240 000 B the regrowth term is smaller (*theory*), so that derived figure is Cubic's and wants the same scoping. m3 the start is a window, not a time: the Result's "about six times slower" is 6.25× fewer bytes in the first flight (*theory*), not a measured wait.
Ready to merge: claude/initial-window-words, b3362d04d.
For the owner: the change only fixes notes. They said the server starts a connection with 12 000 bytes and proposed 38 400; that was the old controller's number, and the one in use since 12-11 starts with 240 000, so the "bigger" setting would actually be smaller. I checked those numbers in the exact library version the server pins, confirmed nothing the server does changed, and found two more notes with the old number to fix later in a wording pass.
