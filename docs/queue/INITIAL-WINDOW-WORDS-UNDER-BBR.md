state: done
started: 2026-12-25 20:30 UTC
heartbeat: 2026-12-25 20:57 UTC
by: zRHhhLvb
outputs: claude/initial-window-words, b3362d04d, PR 915

## Resume

2026-12-25 20:48 UTC: PR 915 open; CI gate running on b3362d04d. Next: read its result (gh api repos/dary-dc/wt-pacs/commits/b3362d04d/check-runs), then ledger.py done.
2026-12-25 20:34 UTC: b3362d04d, draft PR 915 into claude/release-v0. Gate stopped at prerequisites (no wasm-pack/wasm32 in container); by hand: comment budget ok, tuning tests 7 passed, line docs in size. Next: read CI on PR 915, then ledger.py done.
2026-12-25 20:32 UTC: ecf371f3f on claude/initial-window-words: the words corrected in six places. Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/INITIAL-WINDOW-WORDS-UNDER-BBR/gate.log), line doc, draft PR into claude/release-v0.
2026-12-25 20:30 UTC: claimed. Next: the brief.

## Result

Words only, no behaviour: `claude/initial-window-words` b3362d04d, draft PR 915 into `claude/release-v0`; CI green on it (gate product, lab, native; deploy).
*Source*, quinn-proto 0.11.19 from crates.io, its checksum the pin in `scripts/patch_crate.sh` (no patch touches `congestion/`): `bbr/mod.rs:534` `initial_window: K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE`, `:648` `K_MAX_INITIAL_CONGESTION_WINDOW: u64 = 200`; `cubic.rs:266` `14720.clamp(2 * BASE_DATAGRAM_SIZE, 10 * BASE_DATAGRAM_SIZE)`; `congestion.rs:105` `BASE_DATAGRAM_SIZE: u64 = 1200`. *Measured* on the built tree: `tuning.rs`'s test asserts 240 000 under the default and 12 000 under Cubic (7 passed).
Corrected in place, the proposal kept as *was*, scoped to Cubic (its runs' banner `congestion=cubic-restart`) and dated 12-25: the flag's comment (one line, a `docs/defaults.md` pointer), `docs/defaults.md`'s row, `link-conditions.md` item 3 and its measured section; also `transport/design.md` §Decided and `design/wire.md`'s slow-start line, the same words in current-design pages. *Derived:* 38 400 under `bbr` is 0.16 of today's start. No flag moved.
Not changed: dated historical lines (`transport-conclusions.md` 1359, 2787, 2956; `native/` and `lab/` readmes), each about a Cubic run; `client/design.md`:125 already marked superseded. No fix row: nothing else states a current default wrongly.
Gate in the container stopped at its prerequisites (no `wasm-pack`, no `wasm32` target; nothing installed); run by hand: comment budget ok, tuning tests, line docs within 12 288 B; CI ran the full gate.
For the owner: the server's notes said the connection starts by sending 12 000 bytes before hearing back, and proposed 38 400. That was true of the older congestion controller. The one the product has used since 12-11 already starts at 240 000 bytes, so turning on the "faster" 38 400 setting would make the start about six times slower. Only the notes changed; nothing the server does changed. Whether the flag stays is your call in the CHOICES page's item 10.
