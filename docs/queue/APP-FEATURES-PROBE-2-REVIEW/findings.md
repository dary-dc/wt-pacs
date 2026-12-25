# APP-FEATURES-PROBE-2-REVIEW: findings (2026-12-25)

Blind review of `claude/app-features-by-route` at `80ced4531` (PR 838, into `claude/app-options`): `features-by-route/probe.md`
§Protocols 2 and 3, their amendments, §Results 2 and 3, the listed-origin results, §Verdict 2 and 3, the owner's account;
the raw rows under `probe/51702958574/` and `probe/51706396155/`; `wt_server.py`, `ios-common.sh`, `ios-webtransport.sh`,
`ios-lockdown.sh`, `Probe.swift`, `.github/workflows/wkwebview-webtransport.yml`; the needs page's and front page's lines.
The reviewer wrote none of it. Read, not run: no CI job was started.

**No blocker.** Ready to merge: `claude/app-features-by-route`, `80ced4531`.

## What was checked, and how

* **Pre-registered before each counted run** (*measured*, commit and run times from GitHub's API): Protocol 2 `ebe144246`
  01:23:26, Protocol 3 `df867b9a9` 01:34:44, the amendment (TCP_USER_TIMEOUT, the log lines) `5f1cca602` 01:35:54 and its
  code `1ac5d469f` 01:36:46, all before run 51702958574 (created 01:36:50); the listed-origin amendment `cb0f0c507`
  02:03:45 before run 51706396155 (02:04:02). Run 51701988023 failed to build (setup), 51702851164 cancelled after one
  minute with no artifact used.
* **Cells recomputed** from `rows.jsonl` and `lockdown.jsonl` by a script (each route × arm's outcome counted per round):
  27 and 15 rows, then 36 and 15; every cell of both tables and of the listed-origin list as written, 3 of 3. The seeded
  order (seed 20261225 + round) regenerated: round 1's first four loads match the rows' order in both runs.
* **Logs**: `wt-aioquic.log` 18 "alpn chosen", 18 "handshake completed", 18 stream-0 resets with code 268, 18 closes 0x100,
  no request; `wt-aioquic-sessions.log` 9 completions, 9 CONNECTs (`origin` `https://probe-host.test:8443` 6, `probe://app`
  3); the client's SETTINGS in all 27 the same as written but for one reserved identifier; `series-server.log` 6
  "origin not allowed origin="probe://app"" a run (3 rounds × hashes and trust), `series-server-listed.log` 9 sessions,
  none refused.
* **The server named in every iOS row**: each row's `route` carries its arm (`aioquic`, `aioquic-sessions`,
  `series-server`, `series-server-listed`); the Lockdown rows dial none.
* **Quotes at their pins**, re-fetched 2026-12-25: `NetworkTransportSessionCocoa.mm` at `WebKit-7624.2.5.10.5`
  (`7ec8e37dc577`) lines 209, 217, 251, 256 and at `WebKit-7624.5.3.10.4` (`0eba3b386945`) 211, 219, 253, 258, verbatim;
  no tag `WebKit-7624.2.5.10.4` (`git ls-remote`: .10.5 and .10.6 only); `WKWebpagePreferences.mm` 624 at both, 856 at
  the newer only; `UnifiedWebPreferences.yaml` at both: `WebGLEnabled`, `WebTransportEnabled`, `WebCodecsVideoEnabled`,
  `IndexedDBAPIEnabled` each `disableInLockdownMode: true`; drafts -07, -14, -15 (ietf.org archive text): every quoted
  sentence and identifier verbatim, `WT-Available-Protocols` 0 times in -02, -07, -09 and 5 in -12; aioquic 1.2.0
  `h3/connection.py` 659–667, wtransport 0.7.2 `driver/streams/settings.rs` 27–30, `wtransport-proto` 0.7.2
  `settings.rs` 248 (the crates' sources, the versions `Cargo.lock` pins), verbatim.
* **Code inside the brief**: `wt_server.py` adds the settings subclass, the three log lines and `--max-sessions`;
  `ios.sh`'s build, boot, launch and wait moved to `ios-common.sh` unchanged; `Probe.swift` one line (`--lockdown`). The
  workflow: push to its own branch and paths only, `contents: read`, no secret, actions pinned by commit.

## Minors (to the gathering row, no fix row)

* **m1. "By hashes" with the run's CA trusted.** The note to this row's brief asked the hashes arm once without the CA in
  the keychain (APP-FEATURES-PROBE-REVIEW m1); not run and not said. WebKit's source answers it at the runtime's nearest
  tag (*source*, `NetworkTransportSessionCocoa.mm` at `WebKit-7624.2.5.10.5`, 127–128): "if (!hashes.isEmpty())" /
  "return completion(leafCertificateMatchesWebTransportHash(trust, hashes));": with hashes given the trust is the hash's
  alone, so the CA cannot have carried the hashes dial (*derived*). The verdict's "by `serverCertificateHashes`" should cite
  that and say the no-CA run was not done.
* **m2. P2 and P3 not judged against their lines.** P2 predicted "one WebTransport identifier"; the client sent two
  (`0xc671706a` and `0x14e9cd29`): P2 as worded is refuted in its form, which the result does not say. P3's premise (one
  identifier) then does not hold; its arm answers "is -07's enough" directly, which is how the result reads it: say so.
* **m3. The Lockdown fall-through quote's context.** `WKWebpagePreferences.mm` 856 at `WebKit-7624.5.3.10.4` is a
  comment inside `setSecurityRestrictionMode:`, a different setter, and is not at the runtime's tag. The rule it is used
  for is at the runtime's tag in `UIProcess/API/APIWebsitePolicies.cpp` 85: "return m_lockdownModeEnabled ?
  *m_lockdownModeEnabled : WebKit::lockdownModeEnabledBySystem();".
* **n1.** §Protocol 2's first amendment is headed "01:45 UTC" and was committed at 01:35:54; the file's rule is the
  commit's time (`45aec229f`). The order holds either way.
* **n2.** `features-by-route.md` §7 states "refused for want of a max-sessions setting" flatly; `probe.md` labels it
  *derived*.

## For the owner, in plain words

The work holds up. Every number in its tables comes out the same when recounted from the raw records, the tests were
written down before they ran, and the quoted sources say what the page says they say, at the versions it names. Its
two answers stand: an iPhone app's built-in browser does use our fast connection with our real server (once the
server is told to accept the app's own address), and Lockdown Mode switches off everything our viewer needs. Five
small wording points are noted for the final tidy-up; none changes an answer. One of them: the page says the
connection worked "by certificate fingerprint", and the test ran with the certificate also trusted the normal way; the
browser's source code shows the fingerprint alone decides when one is given, so the answer stands, but the page should
say it rests on that reading.
