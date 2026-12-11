# The lab host's hold (docs/queue-2026-12-09.md §The host is one at a time)

held by: HELPER-REINSTALL (local session t-wrk)
since: 2026-12-11 12:16 UTC
heartbeat: 2026-12-11 12:16 UTC
last: PROFILES-INSTALL, 2026-12-11 12:08 to 12:09 UTC: profiles installed at claude/profiles-of-interest 29d5356dd, 2026-12-11 12:09 UTC, smoke (link-profile.sh, hold 4 s, as labrun outside the runner; each applied as §10 lists, shown by tc -s qdisc show, cleared to the default root, no deadline left): clean-40 ok, loss1-40 ok, loss3-40 ok, burst1-40 ok, deep-18 ok (limit 1235), far-40 ok (limit 1000), policer-10 ok (tbf below netem), lte-40 ok, outage ok; no deploy (621caeaa5 host with stats, as found, left so).
