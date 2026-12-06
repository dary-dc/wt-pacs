state: started
started: 2026-12-06 02:27 UTC
heartbeat: 2026-12-06 02:30 UTC
by: PcLGtMus
outputs: findings here; ENDPOINT-ORIGIN-FIX and -FIX-REVIEW appended to docs/queue-2026-11-30.md; mutants in docs/queue/ENDPOINT-ORIGIN-REVIEW/mut.sh; not merged
## Resume
Findings written (below). Running: `scripts/gate.sh --quick` at f35ed571e in the worktree /home/user/eo, after `client/transport/wasm/build.sh` (the gate's prerequisite). Next: record the gate's outcome, set done.
## Result

Read `claude/endpoint-origin` `f35ed571e` against its base `claude/release-2026-12-07` `972b5fe3b` (5 commits, +356/-13). **One blocker.**

* **B1, the phone path is refused** (*measured*). README §Demo "On a phone" serves the page at `http://127.0.0.1:8765` over `adb reverse` and has `DIAL=$LAPTOP_IP scripts/demo-pair.sh` dial both servers at the laptop's address; `lab/viewer/frame-copy.mjs` does the same. The page's host is not the dialled host, so the default rule answers 403, and `demo-pair.sh` passes no `--allow-origin`. Reproduced on the debug build of `f35ed571e` (one container, loopback, `us_cine_smoke`, raw WebSocket upgrades, 127.0.0.2 standing in for `$LAPTOP_IP`): Origin `http://127.0.0.1:8765` dialling 127.0.0.1 → 101; dialling 127.0.0.2 → **403**, logged `origin="http://127.0.0.1:8765" authority="127.0.0.2:44491"`; a page on 127.0.0.2 dialling 127.0.0.2 (the phone without adb, `BIND=DIAL`) → 101. WebTransport applies the same function to `:authority`, which the branch's Chromium probe shows is the dialled host (*derived*, not run on a phone). The gate does not catch it. This week's local phone rows use this path. Fix: ENDPOINT-ORIGIN-FIX.
* **m1** (*measured*, `mut.sh`): 7 of 8 mutants killed; M6, the WebTransport refusal answered 404 instead of 403, survives: `wtransport`'s `SessionRejected` carries no status, so the end-to-end test cannot tell. Say so in the test's doc comment or check the status with a lab client.
* **m2**: `parse_origin` takes `https://h:443`, which a browser never sends (default port left out), so such a list entry silently matches nothing; refuse or normalize it.
* **m3**: `Origins::new` lowercases the list and `admit` also compares ignoring case; one of the two is enough.
* **Checked and holding**: the quotes of draft-ietf-webtrans-http3-17 §3.2 verbatim against the IETF text (2 November 2026); RFC 6455 §4.2.1 and §4.2.2 as quoted; the check runs before `store_for` on both wires; no `Origin` admitted (the native and lab clients); `null` and a prefix host refused; IPv6 hosts; the deploy (page `https://DOMAIN`, `WT_URL` `DOMAIN:4433` and `:4434`, `check_equivalence.sh` on 127.0.0.1) unaffected. Server suite green at `f35ed571e` (157 + 7 + 1); comment budget ok. The departure from the brief (the page cannot name the refusal) is sourced and stands. The owed draft PR: ENDPOINT-ORIGIN-FIX opens it.

**For the owner, in plain words.** The change makes the server serve only pages from the same host name the page connected to, which is right for the deployment and needs no setting there. But the way we put the viewer on a phone breaks: the phone loads the page from its own `127.0.0.1` (through the USB cable) and then connects to the laptop by its network address, so the names differ and the server now says no. I reproduced it: the same request is accepted when the names match and refused when they differ. The fix is small and goes where the mismatch is made: the script that starts the phone setup tells the server which page addresses to accept. A fix row and its review are queued; the release takes the branch only after them.
