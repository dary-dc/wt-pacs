# WKWEBVIEW-HASHES-UNTRUSTED-REVIEW: findings (2026-12-25)

Blind review of `claude/app-features-by-route` at `fe9e12eaa` (commits `890228dbf`, `ec44bb58b`, `b42f8d288`, `579c26062`,
`fe9e12eaa`; PR 838), against the brief, §Reviews and `probe.md` §Protocol 5. No blocker.

## What was checked, and how

* **Protocol before the run** (*measured* from git and the Actions API): `890228dbf` 03:15:10 and `b42f8d288` 03:56:58 UTC;
  `b42f8d288` is an ancestor of `579c26062`; run 51720677422 created 03:57:07 on `579c26062`, job 03:57:10–04:40:35, success.
  The setup run 51715508713 (`ec44bb58b`) is kept raw and counted for nothing, as the protocol says.
* **The keychain shown empty in that run's log** (job log fetched 2026-12-25, lines 734–737 and 888–891): "bare ... rows 0,
  the run's CA in 0" / "bare stores 1, the run's CA (SHA-1 cb78bde8…) absent", after boot (04:09:40) and after the loads
  (04:39:54); `ca` "rows 1, the run's CA in 1 ... present" both times, so the reader can see the CA. `ios-common.sh`
  `boot_device` skips `simctl keychain add-root-cert` only for `bare`. Behavioural cross-check: I-net on `bare` -1202, 6 of 6.
* **The quote at its pin**: `git ls-remote` gives tag `WebKit-7624.2.5.10.5`'s commit `7ec8e37dc577a7aa…`; the file fetched
  at the tag; lines 101, 119, 127, 128, 185, 229, 245 read verbatim as quoted. No tag `7624.2.5.10.4` exists; 10.5 is the
  nearest above. Lines 113–114 also refuse a leaf outside its validity window (the theory's "validity" covers it).
* **Each cell against its line** (recomputed from `rows.jsonl` and `native.jsonl`, script in this review's session):
  `bare` right I-app 3/3 and Safari 4/4 (round 1 opened twice) ready, 32 frames exact, 33554432 bytes; `ca` right, all three
  routes 3/3 the same; wrong, five cells 3/3 `WebTransportError` source `session`, not ready; I-net `bare` 6/6 -1202;
  `isSecureContext` true in every page row; no `byTrust` in any row. H1 (I-net not run), H2, H3 hold as written.
* **The order**: the 36 loads in the job log equal `random.Random(20261227 + round).shuffle` of the 12 loads, rounds 1–3.
* **The server's side** (`series-server-listed.log`): 15 "error 46" handshakes (5 wrong cells × 3), 16 sessions reading 32
  frames (15 right loads + Safari's duplicate). The page's `right` hash decodes to the log's `cert_sha256` `ffbe2229…7032`.
* **The workflow**: push to the row's branch only, `permissions: contents: read`, no secret, actions pinned by commit.
  Comment budget ok on the four probe files touched.

## Minors (wording; none blocks, gathered by the closing row)

* **m1** `features-by-route.md` n12 line (334–335) puts "by `serverCertificateHashes` alone, *measured* … with no CA trusted"
  on **I-net**; I-net was not run untrusted. The no-CA result is I-app's and Safari's; on I-net only the CA-trusted
  wrong-hash refusal shows the hash decides. Say "from I-app and Safari; I-net with the CA trusted".
* **m2** `probe.md` stamps: Protocol 5's header says "pre-registered 03:25 UTC", its commit is 03:15; "Amended 04:05 UTC",
  its commit 03:56. Both still precede the run; the headers should carry the push times.
* **m3** Verdict 5's "Corrects §Verdict 2 and 3's open clause: … taken by their hashes" is *derived* (the source and this
  run's wrong-hash refusal with the CA trusted), not measured in those runs: label it.
* **m4** The row's ledger Result's plain words, "an iPhone app needs no publicly trusted certificate", go past the
  simulator scope; `probe.md`'s owner account bounds it correctly.

Not run here: `scripts/gate.sh` (a review that merges nothing; CI's gate did not run on this branch).

ready to merge: claude/app-features-by-route, fe9e12eaa
