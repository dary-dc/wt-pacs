state: done
started: 2026-12-22 00:12 UTC
heartbeat: 2026-12-22 00:40 UTC
by: isDzi4eN
outputs: claude/rootless-publish 110ba2809, draft PR 608

## Resume

2026-12-22 00:39 UTC: docs done 110ba2809 (design T7 decided, network-mode status, line doc). Running scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/ROOTLESS-PUBLISH-DROPS/gate.log. Next: commit gate log to ledger, draft PR into claude/release-v0, ledger done.
2026-12-22 00:39 UTC: results pushed a2943200d (rows lab/network-mode/rows/counted, page Results). Next: design.md T7 to Decided, network-mode.md status line, docs/lines/transport.md, gate --quick, draft PR into claude/release-v0, ledger done.
2026-12-22 00:28 UTC: smoke run 50933388215 ok (rows in lab/network-mode/rows/smoke-1); counted run pushed at 1fc1dd538 (6x3). Next: wait on the network-mode run for 1fc1dd538, download artifact into lab/network-mode/rows/counted/, analyse, write Results + design.md T7 line + line doc, draft PR into claude/release-v0.
2026-12-22 00:16 UTC: pushed page 2c1f3589b (pre-registered protocol) and harness+workflow 67c11f5aa (smoke ask 1x1) on claude/rootless-publish. Next: read the network-mode workflow run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/rootless-publish), fix, then set ask.json to 6x3 for the counted run.
2026-12-22 00:14 UTC: claimed; plan: CI runner (ubuntu-24.04) rootless podman, client in a netns over veth, arms host vs pasta publish x bbr/cubic-restart x open/wifi-netem; page docs/transport/evidence/rootless-publish.md pushed before the run; branch claude/rootless-publish from release-v0 aa8e4958e. Next: write page, lab/network-mode/, workflow.
2026-12-22 00:12 UTC: claimed. Next: the brief.

## Result

done 2026-12-22: §6's check run as written with rootless podman on a GitHub-hosted runner (podman 4.9.3, pasta from passt 0.0~git20240220.1e6f92b-1, preinstalled); page docs/transport/evidence/rootless-publish.md pre-registered at 2c1f3589b, amended after the smoke run at 1fc1dd538, counted run = workflow run 50935241662 on 1fc1dd538, raw rows lab/network-mode/rows/counted/.
Measured: rootless publish dropped datagrams at pasta's tap in 14 of 36 counted loads at 0.8-2.9 Gbit/s (bbr 8 of 18, cubic-restart 6 of 18), the runner unsaturated (pasta at most 0.67 of a core); the server counted them as loss; host arm had none.
At 218 Mbit/s, 10 ms (home Wi-Fi median): no tap drop, fills tie (rootless slower in 7 of 18 under each controller, median ratio 0.974, 0.999).
Not predicted: rootless cubic-restart lost ~2 830 packets a fill at the rig's own netem queue on the sending host (pasta un-batches GSO, derived), ~1 490 congestion events a fill against 0; a rig placement, not shown for a deploy.
Verdict: outcome A at the unshaped link, C at Wi-Fi rate; host networking kept (owner's 2026-12-01 choice), now measured; T7 moved to Decided in docs/transport/design.md.
Fixtures and limits: one 4-vCPU runner, one veth + netem, a native quinn client on the same machine, one synthetic 23 MB series; not a NIC, radio, browser or phone; where between 218 Mbit/s and 0.8 Gbit/s drops begin is unmeasured.
Gate: scripts/gate.sh --quick stops at its WASM prerequisite in this container (log docs/queue/ROOTLESS-PUBLISH-DROPS/gate.log); no product code changed; comment budget passes.
Outputs: claude/rootless-publish 110ba2809, draft PR 608 into claude/release-v0; ROOTLESS-PUBLISH-DROPS-REVIEW next.
Owner: no decision needed.
