state: done
started: 2026-12-06 05:10 UTC
heartbeat: 2026-12-06 05:26 UTC
by: nQqPXyJM
outputs: findings here and in PR 500's body §Fix review; gate log CERT-RENEWAL-FIX-REVIEW/gate-quick.log; no branch pushed; not merged (RELEASE-V0-GATHER carries the branch)
## Resume
Done. No blocker: HEALTH-PROBE's need is met. The release line doc lives on `claude/cert-renewal`, which this review does not
push (as CERT-RENEWAL-REVIEW); the two minors are for RELEASE-V0-GATHER or HEALTH-PROBE to take or leave.

## Result
1. **No blocker.** B1 and B2 closed, each with a test that fails without its fix; nothing else changed.
2. **B1** (*measured*): the README's own `ln -s` line, run with the hooks folder replaced by a temp one, and its `deploy/.env`
   block, run with `DOMAIN=pacs.example`; the link called from `/` as certbot would, `RENEWED_DOMAINS=pacs.example`, a stub
   docker: exit 0, the pair copied (0644 chain, 0600 key), the servers restarted, web reloaded.
3. **B2** (*measured*, same setup): `RENEWED_DOMAINS=other.example`: one log line, exit 0, the key unchanged, no docker call.
4. **Mutants** (seven, written here, not the fix's list): drop `readlink -f` (2 failures), drop the check (1), a substring match
   (1), the check on a call by hand too (4), the host keeping its port (6), the check falling through (1): killed. **Survives**:
   exit 1 on another domain (n1).
5. **Quotes** re-read at the source 2026-12-06, verbatim: certbot's hooks folder sentence and `$RENEWED_DOMAINS`, "Certbot
   v2.3.0 and newer" heading `certbot reconfigure`; packages.debian.org bookworm "certbot (2.1.0-4)". The choice of (a) holds.
6. **Gate**: `scripts/gate.sh --quick` at `a985c55f9`: GATE OK in 697 s, 57 steps, browser steps run; skipped as the gate names
   them (ingest, native, stacks, DICOM, Firefox, nginx's check, the decoders' rebuild and absence checks). Prerequisites installed
   first: wasm-pack, the wasm32 target, the WASM client, openjph, xxh3, Python xxhash. Comment budget ok on both scripts.
7. **Fixtures and limits**: one cloud container, stub docker and chown; certbot, nginx and a docker daemon not run; no real
   renewal, no real certificate.
8. **For the owner, in plain words**: the two problems the first review found are fixed and I checked them the way you would
   install it: I ran the README's own install line and settings block against a scratch folder, then called the script the way
   certbot does. For wt-pacs' own address it copies the new certificate in and restarts the servers; for any other site's
   certificate on the same machine it writes one line and does nothing. The fix's choice (a check inside the script rather than
   certbot's per-certificate setting) is right for Debian 12, whose certbot is too old for that setting. Two small things are
   left, neither harmful.

## Findings

Reviewed from the fix's diff `7a67fdade..a985c55f9` (`deploy/renew.sh`, `deploy/renew_test.sh`, `deploy/README.md`,
`docs/lines/release.md`); session nQqPXyJM wrote none of CERT-RENEWAL or its fix.

**Minor.**
* **n1.** certbot: "If a hook exits with a non-zero exit code, the error will be printed to `stderr`". The other-domain test runs
  the hook with `|| true`, so a hook exiting 1 there (an error line in certbot's log at every other site's renewal) passes.
  Optional: assert exit 0 in that test.
* **n2.** A wildcard certificate covering `WT_URL`'s host (`RENEWED_DOMAINS=*.example.com`) is ignored: the whole-name match
  does not expand it. Outside the README's path (it issues for `$DOMAIN`); optional: one line in §Renewal, or the wildcard matched.
* m2, m3 of CERT-RENEWAL-REVIEW stay as found, as the fix said.
