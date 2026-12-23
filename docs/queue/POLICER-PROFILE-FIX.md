state: done
started: 2026-12-23 07:33 UTC
heartbeat: 2026-12-23 07:46 UTC
by: GhGkFpxW
outputs: claude/policer-profile-fix 77b6ff286 (PR 722)

## Resume

2026-12-23 07:42 UTC: b03ba03f1 pushed: hits from matchall rule hit; run 2 (95cc45423) showed the action's pkt counts a bundle's datagrams; next: read run on b03ba03f1, fix lab-host.md §10's decision count line, PR
2026-12-23 07:36 UTC: ad9d44bbe pushed (helper, test, workflow policer-profile.yml); next: read its run: gh api 'repos/dary-dc/wt-pacs/actions/runs?branch=claude/policer-profile-fix'; then lab-host.md §10, line doc, PR
2026-12-23 07:34 UTC: claimed; branch claude/policer-profile-fix from claude/h2-arm-build eec49a941; next: a police filter on a prio after the splitter in lab/host/egress-profile, its test, CI run
2026-12-23 07:33 UTC: claimed. Next: the brief.

## Result

Done. `claude/policer-profile-fix` 77b6ff286, draft PR 722 into `claude/h2-arm-build`, not merged.
`lab/host/egress-profile`: `policer-10` is a `matchall` `police rate 10mbit burst 32kb mtu 64kb conform-exceed drop` on a `prio` between the splitter and netem; the `tbf … limit 3kb` below netem is gone. Other profiles unchanged.
**Measured** on a GitHub runner (7.0.0-1020-azure, iproute2 6.1.0, run 51278658988, rows `lab/host/rows/policer-profile-2026-12-23/`), sends of 3/7/24/32 datagrams of 1 200 B, bucket full, 5 trials: this branch 3/7/24/26, rule hits 330 for 330 datagrams; the old queue (mutant) 2/2/2/2; a `clsact` egress police (mutant) 3/7/24/0, 20 decisions. 26 = 32 kB ÷ 1 242 B (derived). Both mutants fail the new check at the intended line; the profile's existing checks pass.
Found on the way: the police action's packet count counts a bundle's datagrams (331 under the bundle mutant), so decisions are read from matchall's rule hits.
Docs: `docs/design/lab-host.md` §10 corrected in place (table row, the paragraph, the old queue's measured cut); line doc.
Gate: stops at its prerequisites here (no wasm build, an install the procedure forbids; this branch's gate has no --brief nor line-doc size step); comment budget, bash -n, the workflow's YAML, h2_read_test run: `docs/queue/POLICER-PROFILE-FIX/gate.log`. No shellcheck here; no ip/tc here, so the namespace test ran on the runner only.
Fixtures and limits: a runner's veth and kernel, not the lab host; a model of a policer, no provider's.
No new defect left without action: earlier `policer-10` rows measured the old queue (POLICER-BUNDLES' finding, already in `h3-fetch.md`); a rerun on the host waits on the reinstall below. Next: POLICER-PROFILE-FIX-REVIEW.
In plain words: the lab host's "strict limiter" setting was really a tiny two-packet waiting room behind a holding pen that released everything at once, so it threw away almost every packet of each burst no matter how much allowance was left. It now checks each packet as it arrives against the allowance, as a real limiter does; a test on a GitHub machine shows bursts that fit now arrive whole and a burst too big arrives in part, and the test catches both wrong versions.
Owner: once PR 722 is merged, reinstall `lab/host/egress-profile` on the lab host before any `policer-10` run there.
