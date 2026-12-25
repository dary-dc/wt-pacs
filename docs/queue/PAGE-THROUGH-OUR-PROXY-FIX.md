state: done
started: 2026-12-25 20:50 UTC
heartbeat: 2026-12-25 20:51 UTC
by: rwNBrbsk
outputs: claude/page-through-our-proxy, aeda60ee2, PR 909

## Resume

2026-12-25 20:51 UTC: B1 and m1-m4 corrected in docs/app/evidence/page-through-our-proxy.md at 4935e1ceb; next: line doc, comment budget and line-doc size on a scratch merge onto claude/app-docs-gather, then done
2026-12-25 20:50 UTC: claimed. Next: the brief.

## Result

Done: B1 and m1 to m4 corrected in place in docs/app/evidence/page-through-our-proxy.md on claude/page-through-our-proxy at aeda60ee2 (PR 909, draft, into claude/app-docs-gather); documents only, no rerun, no code change.
* §2: the server end opens the target the stream's first byte numbers (an index crosses, never an address); the old line quoted as corrected.
* §4 price: no client is authenticated (the pin guards the phone, not the server); a loopback-only target is widened to the end's UDP port; a token or client certificate and public targets only as *theory*. m4 added (Android loopback port any app can dial, *theory*).
* §4 as measured: nginx saw 172.18.0.1 for both arms; the proof is the time-and-bytes match (six 101 lines of 102 485 817-821 B against six relay streams of 103 038 580-624 B, recomputed here from compose.log and relay-server.log; iOS's four BadRecordMac ends); admission counting the relay stays *theory*.
* m1 heading 18:04; m2 Android alter mutant did not reach the frames' path; m3 run 51818354763 listed.
* One correction to the findings' wording, from the code: on iOS series-server bound 0.0.0.0, so 127.0.0.1:4433 was not loopback-only; the widened loopback target is Android's 127.0.0.1:443 (deploy/compose.yml publishes on 127.0.0.1 by default) behind 0.0.0.0:4434. The page names Android's.
* "For the owner" unchanged: no corrected line is in it.
Checked: merged onto claude/app-docs-gather in a scratch tree, clean; comment budget ok; every line doc within 12 288 bytes. scripts/gate.sh not run (docs only); CI did not run.
For the owner: the page's lines about the relay's safety now say plainly that anyone who can reach its port can use it to reach our server; nothing else in the verdict changes.
