state: done
started: 2026-12-25 20:31 UTC
heartbeat: 2026-12-25 20:37 UTC
by: brgP5Us4
outputs: claude/finger-scroll-cell 0831b5ab8, draft PR 916

## Resume

2026-12-25 20:36 UTC: pushed §6 of docs/client/evidence/finger-scroll.md on claude/finger-scroll-cell 0831b5ab8; next: the queue's §The phone: one sitting line on claude/work-ledger, gate, draft PR into claude/release-v0, done
2026-12-25 20:31 UTC: claimed. Next: the brief.

## Result

Done, nothing run, no product change. `docs/client/evidence/finger-scroll.md` §6 on `claude/finger-scroll-cell` 0831b5ab8, draft PR 916 into `claude/release-v0`: the phone cell for `SLICE_PX`.
Decides 4, 8 or 16 CSS px a slice (or one by the series); bars *precise* (11 of 12 stops on target, far-stop median overshoot ≤ 1) and *crossing* (median stroke ≥ half the series); outcomes K, F, C, S, N, each with its next row.
Measures from the visit report's steps (`?telemetry=1`): slices per stroke, overshoot and error per stop (near, mid, far), each step's paint wait; the frames the window must hold at the hand's peak rate, derived.
Series `usb_cine` (64 frames) and `dbts_a1` (56): both fit their memory window whole (derived), so the cell times the hand, not the link. Arms are three page origins, each the sitting's build with one line changed; the A/B/C to px map drawn at set-up, read after the ratings.
Order and every target fixed by seed `20261225-finger` (12 blocks, 2 rounds); the owner's hand is the only operator; about 30 min added (derived).
Found and corrected in place: §4 item 2 said a flick stops the moment the finger lifts; as built and tested it runs on to the hand's slice. §6 measures that run-on as overshoot.
The sitting's line added to §The phone: one sitting (ledger 0d9c23919), ready when FINGER-SCROLL-CELL-REVIEW is done.
Gate: not run here (prerequisites stop on the unbuilt WebAssembly client; nothing installed); the line-doc size step run by hand, within 12 288. No code changed; CI's gate on PR 916 is the check.
Limits: one phone, one hand, 24 stops an arm; series of 56–64 slices only; refresh rate not read.
For the owner: the page now says exactly how you will try the finger scroll on the phone. You get three versions of the viewer that differ only in how far your finger moves per slice, labelled A, B and C so you don't know which is which. On two series you do two long swipes and six "stop on this slice" moves for each. The viewer's own report records every slice shown. That tells us whether 8 px is right or whether to change it. It takes about half an hour of the sitting.
