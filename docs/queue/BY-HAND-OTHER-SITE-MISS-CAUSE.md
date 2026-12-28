state: done
started: 2026-12-28 02:17 UTC
heartbeat: 2026-12-28 02:47 UTC
by: jD1FEyHP
outputs: claude/by-hand-other-site-miss-cause d032405d01, PR 1089; raw rows 1c483e60d3

## Resume

2026-12-28 02:45 UTC: 03:35 UTC: all runs read; raw rows ledger 1c483e60d3; branch 831f896e83 (workflows restored). Runner stand-in: HTTP/2 probes failed (curl 55) 53 times beside ~3200 reloads (same config 23/40013, swap 21/40269, h2 arm 9/26643), each 0.104-0.111 s after the reload sent; none 0/40951; HTTP/1.1 0/27359. by-hand reruns 0/14766 in 18. Next: section in server-alone.md, line doc, gate pieces, draft PR, fix row + review appended, done
2026-12-28 02:34 UTC: 03:10 UTC: run 52209834848 (runner stand-in): none 0/22918, same 13/22518, swap 8/22554 probes curl exit 55, each ~0.106 s after the reload was sent; 12 by-hand reruns 0/8765 (raw rows on ledger). Read in nginx 1.24.0/1.31.11 source: a fresh HTTP/2 connection is idle until its first stream, and graceful shutdown closes idle ones. Next: h1-vs-h2 run (pushed), then evidence section in server-alone.md, restore workflows, PR, fix row
2026-12-28 02:29 UTC: 02:55 UTC: runner stand-in run 52209545945 died at curl exit 55 in its first swap block, both jobs (~0.1 s after a reload that dropped the zone); raw rows on ledger. ed93905107 pushed: arms swap/same/none, all probes kept (run pending). Local container: 0 misses of 17593 probes beside ~1100 reloads. Next: read the new stand-in run and the by-hand runs
2026-12-28 02:27 UTC: 02:44 UTC: 059fd0974e pushed (other-site-reload.yml stand-in on the runner); runs 52208956991, 52209545857 (by-hand x6 each), 52209545945 (stand-in) in progress. Local stand-ins: 0 misses of 8163 (plain reload) and of ~5600 (swap) probes. Next: read runs, raw rows to the ledger, evidence, restore trigger, remove stand-in workflow
2026-12-28 02:22 UTC: 02:36 UTC: a736e2b851 pushed (by-hand.yml: listen-http2-bbr x6, watch timed + curl exit; trigger on this branch); run 52208956991 in progress; local stand-in (nginx 1.24.0, reload every 0.25 s vs none, seeded interleave) running in scratch. Next: read run, commit raw rows to docs/queue/BY-HAND-OTHER-SITE-MISS-CAUSE/, evidence in server-alone.md, restore trigger+matrix
2026-12-28 02:19 UTC: 02:30 UTC: branch claude/by-hand-other-site-miss-cause at release-v0 8f4e57e668. Read: the 000 fell ~68.15 s (derived from 0.24 s/probe), the back phase's nginx -s reload at 1798422568.077; not a 2 s timeout (back's 27 probes in 6.45 s). Next: local stand-in (nginx 1.24.0, reload loop + curl loop), then 5+ CI runs of listen-http2-bbr with timestamped probes and exit codes
2026-12-28 02:17 UTC: claimed. Next: the brief.

## Result

**Done: draft PR 1089 into `claude/release-v0`, `claude/by-hand-other-site-miss-cause` `d032405d01`.** Evidence: `docs/design/deploy-from-zero/server-alone.md` §The other site's one miss. Raw rows: `docs/queue/BY-HAND-OTHER-SITE-MISS-CAUSE/` (`1c483e60d3`), with both workflows as they were run.
1. *Derived* (run 52204511224): the `000` was a fast failure, not curl's 2 s limit. It came within one probe (0.24 s) of the way back's `nginx -s reload`.
2. *Measured*: 18 reruns of `listen-http2-bbr`, probes timed with curl's exit code kept: 0 failed of 14,766, beside 90 reloads.
3. *Measured* on `ubuntu-24.04` runners with Ubuntu's nginx 1.24.0 and nothing of ours, probes sent back to back, arms interleaved:
   - no reload: 0 of 40,951 failed;
   - reload, configuration unchanged: 23 of 40,013;
   - reload swapping the page's site: 21 of 40,269;
   - HTTP/2 against HTTP/1.1 beside the same reloads: 9 of 26,643 against 0 of 27,359.
   Every failure was curl exit 55, 0.104–0.111 s after the reload was sent.
4. *Read* in the nginx 1.24.0 and 1.31.11 source: a new HTTP/2 connection counts as idle until its first stream. A stopping worker closes its idle connections.
5. Verdict: the cause is nginx's own reload, not the runner and not the page's change of site. A local container saw none in 17,593 probes, so the race depends on timing.
6. Appended: BY-HAND-RELOAD-HTTP2, the page's words and the proof's watch timed, and its review.
Limits: x86-64 runners, loopback, one nginx version run, curl the only client. CI's gate did not run (docs-only net diff). The link check was run by hand: 3 pre-existing missing links. Line-doc size on the merge with PR 1087: 12,275 bytes. Merging with PR 1087 conflicts only where both append to the end of `server-alone.md`; the fix is to keep both sections.
**For the owner:** the one failed request to the host's other site was not caused by our server or by a fault of the page. nginx itself can drop a browser connection that is just opening, over HTTP/2, at the instant any reload takes effect. Your own reloads do the same. This happened about once in 50 to 100 reloads when a connection was always opening, and much more rarely in normal traffic. The page will say so where it reloads nginx.
