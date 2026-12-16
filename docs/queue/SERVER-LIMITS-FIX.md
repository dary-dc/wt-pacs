state: done
started: 2026-12-16 13:00 UTC
heartbeat: 2026-12-16 14:10 UTC
by: dvmY6MZH
outputs: claude/server-limits-fix 28ac267bc, PR 549

## Resume

2026-12-16 13:58 UTC: 15:05 gate run 4 green to the docker step (no daemon here; started one); rerunning gate --brief; next: push gate log, ledger.py done
2026-12-16 13:43 UTC: 14:45 gate run 3 red on the_half_rtt_flight_fits_what_a_client_keeps_undecrypted under the full suite (no Rust changed; passes alone 3 of 3); rerunning gate --brief; next: push gate log, ledger.py done
2026-12-16 13:34 UTC: 14:30 PR 549 open; viewer check --phones green in gate under Chromium 141; rerunning gate --brief after installing CI's deps (earlier stops were this host's missing tools); next: push gate log, ledger.py done
2026-12-16 13:19 UTC: 14:05 draft PR 549 open (claude/server-limits-fix 28ac267bc into claude/release-v0); gate --brief running under Chromium 141 (CHROME_PATH from playwright 1.56.1); next: push gate log, ledger.py done
2026-12-16 13:15 UTC: 13:50 fix be840423d + docs 28ac267bc on claude/server-limits-fix; running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SERVER-LIMITS-FIX/gate.log; next: draft PR into claude/release-v0
2026-12-16 13:14 UTC: 13:40 cause shown (Chromium 141 holds closed pages' sessions to the 30 s idle timeout; 16 open from 127.0.0.1 at fullScreen); fix be840423d on claude/server-limits-fix (check's server --max-sessions-per-address 64), mutated; next: admission.md §2026-12-16, line doc, gate --brief, draft PR
2026-12-16 13:00 UTC: claimed. Next: the brief.

## Result

Done. Cause shown (measured, loopback, the gate's 3-frame grey-16 series): under CI's Chromium 141.0.7390.37 (playwright 1.56.1) a closed page's session is released only at the QUIC idle timeout, about 30 s after it opened; the phone check opens 16 pages from 127.0.0.1 in about 28 s, so the full-screen page's dial is the 17th and the bound of 16 refuses it. Bound at 64: peak 22 open, green. Chrome 158: released within 0.4 s of the page closing, green 5 of 5 at 16.
Fix, option (b): the check's own server runs with `--max-sessions-per-address 64` (`client/viewer/check.mjs` `host()`); the product's 256 and 16 unchanged. Mutated: the flag at 16 turns `--phones` red again under Chromium 141; at 64 green twice.
Evidence: `docs/transport/evidence/admission.md` §2026-12-16; `docs/lines/release.md`. Gate `--brief` green under Chromium 141 (`docs/queue/SERVER-LIMITS-FIX/gate.log`), after this host's missing tools were installed; one earlier run red on `the_half_rtt_flight_fits_what_a_client_keeps_undecrypted` (no Rust changed; passes alone 3 of 3: a load flake, not shown otherwise). A PR into `claude/release-v0` runs no CI; the review reads the push's CI after merging.
Fixtures and limits: one host, loopback, one run per browser unless noted; the 30 s is derived from the times, quinn's source not read.

For the owner, in plain words: the new 16-sessions-per-address limit was not wrong; the test was. The test opens sixteen phone-sized pages one after another from the same machine, and the older Chromium that CI uses does not tell the server when a page closes, so the server keeps each one counted for half a minute. The seventeenth page was refused. The test's own server now allows 64; your 16 stays for real readers. A reader on such a browser would only meet it by opening sixteen pages within 30 seconds from one address.
