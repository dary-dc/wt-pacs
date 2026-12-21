state: done
started: 2026-12-21 14:03 UTC
heartbeat: 2026-12-21 14:20 UTC
by: HxnYTYnp
outputs: claude/network-change-split-tools cae490725, PR 583

## Resume

2026-12-21 14:17 UTC: 063aa68fc: phone_net.py + collector --phone-net, tests mutated, READMEs. Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/NETWORK-CHANGE-SPLIT-TOOLS/gate.log), draft PR into claude/release-v0, docs/lines/transport.md, ledger.py done.
2026-12-21 14:15 UTC: 79487c837: page rows + observe.js + run.mjs --change, headless rows in docs/queue/NETWORK-CHANGE-SPLIT-TOOLS/headless (8a24c7c9c). Next: lab/devices/phone_net.py (adb logcat -v epoch, ip -ts monitor, clock check) + collector --phone-net; tests; README; docs/lines/transport.md; gate.
2026-12-21 14:08 UTC: 9e803b847 on claude/network-change-split-tools: lab keys networkChange (redial|recycle) and transportFileOnFailure in the downloader, tested, 5 mutants killed. Next: lab/session-survival observed worker (WebTransport/fetch/network rows) + page params change= follow=; then lab/devices/phone_net.py; headless check; gate.
2026-12-21 14:06 UTC: Read the brief and network-change.md §6. Design: a lab worker wraps WebTransport/fetch/network events and imports the downloader unchanged; two lab keys (networkChange redial|recycle, transportFileAfterFailure); lab/devices/phone_net.py for logcat/ip monitor with a clock check. Next: branch claude/network-change-split-tools from origin/claude/release-v0, build, test, gate.
2026-12-21 14:03 UTC: claimed. Next: the brief.

## Result

Done: claude/network-change-split-tools cae490725, draft PR 583 into claude/release-v0, not merged.
(1) The lab page's rows: lab/session-survival/observe.js wraps WebTransport and fetch in the page's worker ahead of the unchanged downloader: change/online/offline, each dial's start, ready and failure, transport.closed with code and reason, the transport file's fetch, all at the shared clock, plus (at, Date.now()) pairs. (2) lab/devices/phone_net.py: logcat -v epoch -s ConnectivityService, ip -timestamp monitor, clock checks against the host; collector.py --phone-net. (3) Lab keys networkChange (redial|recycle) and transportFileOnFailure, page params change= and follow=always|failure, off unless asked; the viewer passes neither.
Checked: downloader tests 5 mutants killed; phone_net/collector tests 4 mutants killed; every new row seen headless in the cut cell, one round per option on loopback (rows in docs/queue/NETWORK-CHANGE-SPLIT-TOOLS/headless/; they time nothing); comment budget ok.
Not run: the full gate stopped at its prerequisites (no wasm-pack in the container; not installed, per the procedure); every client and lab test the change touches run by hand, green; no CI run fires on this branch.
Theory: the logcat line "Switching to new default network for:" is read from AOSP Connectivity main 2519a7873, not seen on a phone; ip monitor's permission under adb shell is unknown.
The brief says "two options" and lists three; all three are built (follow=always is the viewer's own behaviour, added as the comparison arm).
For the owner: the lab page can now say, on a phone, when Android switched networks, when the browser told the page, when the old session closed and why, and when each new dial started, failed or opened, on clocks that can be laid side by side. Three dial behaviours can be switched on per run to see whether dialling sooner, or before the old network goes, shortens the wait. Nothing was measured on a phone yet.
