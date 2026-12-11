# The lab host's hold (docs/queue-2026-12-09.md §The host is one at a time)

held by: H2-ARM-RUN (blocked: the host's job runner has not answered job 20261211-1619-h2r-a2b, hung since 16:47 UTC; the deploy back 20261211-1805-h2r-back is queued behind it. Take the host only after a local look at the runner, docs/queue/H2-ARM-RUN.md §Result)
since: 2026-12-11 16:46 UTC
heartbeat: 2026-12-11 18:07 UTC
last: HELPER-REINSTALL, 2026-12-11 12:16 to 12:17 UTC: helper reinstalled at claude/h2-arm-build aa24a713a (profiles of 29d5356dd included), 2026-12-11 12:17 UTC, smoke: route-bbr/route-clear ok, clean-40 ok (route-bbr to a TEST-NET-1 address added the route with congctl lock bbr and loaded bbr, route-clear removed it and its deadline, a 5 s deadline alone removed it, the gateway, a container and loopback address refused; clean-40 by link-profile.sh applied and cleared to the default root; lte-40 at install the same); no deploy (621caeaa5 host with stats, as found, left so).
