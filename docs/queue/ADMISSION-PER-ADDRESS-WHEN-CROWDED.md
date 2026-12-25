state: done
started: 2026-12-25 20:30 UTC
heartbeat: 2026-12-25 20:41 UTC
by: pUXmZ6hp
outputs: claude/admission-when-crowded d19eb0d86, PR 918

## Resume

2026-12-25 20:34 UTC: e21b16308 docs done; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/ADMISSION-PER-ADDRESS-WHEN-CROWDED/gate.log, then draft PR into claude/release-v0
2026-12-25 20:33 UTC: d6052ab71 code+tests on claude/admission-when-crowded (option 1, tests fail on parent and 2 mutants); next: WIRE.md §How many sessions, defaults.md rows, line doc, gate, draft PR
2026-12-25 20:30 UTC: claimed. Next: the brief.

## Result

Option (1) built on `claude/admission-when-crowded` (from `claude/release-v0` f238db911): the per-address bound applies only once half of the bound in all is taken, the threshold the retry already uses; no new flag or number (`admission.rs`, `admit`).
(2) not taken: the retry proves an address, it does not count one, so without the per-address bound one proved host could take every place left once crowded; kept, one address holds at most half the places uncrowded (128 by default), none past 16 crowded (*derived* from the code; WIRE.md §How many sessions a server admits, corrected in place).
Checked: a server test opens 17 sessions from one 127.0.0.1 on each carrier, admitted at the defaults and the 17th refused at 32 places in all (16 taken = half); a unit test of an uncrowded address past its own bound. Both fail on the parent and on two mutants (crowded always, crowded never). The retry's test (`half_of_either_bound_taken_is_crowded`) unchanged and passing; three tests whose limits assumed the old rule moved to a crowded bound (4 or 2 places in all), their claims kept.
Fixtures: loopback, one address, wtransport/tungstenite test clients; no browser, no measurement, nothing on a phone.
Docs: defaults.md's two rows, WIRE.md's section, deploy/README.md's three mentions, transport design's rule and a Decided row, admission evidence §2026-12-25, line doc; probe.cjs and the viewer check bound the sessions in all so their refusals keep their meaning (not rerun).
Gate: CI did not run; locally the product part stops at its prerequisite (no wasm-pack here, not installed by rule), so browser steps not run; comment budget, settings guard, line-doc size, links (3 unresolved, pre-existing), server tests default and telemetry, no-io_uring check, lab and native parts (--quick) green: logs in this row's folder. Draft PR 918 into claude/release-v0.
For the owner: before, a hospital or office whose readers share one public address could open only 16 pages at once, even on an idle server. Now any number open while the server is under half full; once it is half full, each address is held to 16 again so one site cannot crowd out the rest.
