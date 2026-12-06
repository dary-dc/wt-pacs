state: done
started: 2026-12-06 04:36 UTC
heartbeat: 2026-12-06 04:53 UTC
by: m3xeh4kx
outputs: claude/cert-renewal a985c55f9 (06476f598, a985c55f9); PR 500 body §Fix; gate log docs/queue/CERT-RENEWAL-FIX/gate-quick.log; not merged
## Resume
Done. CERT-RENEWAL-FIX-REVIEW is next (by a session that wrote neither); HEALTH-PROBE waits for it.

## Result
1. **B1 closed**: `deploy/renew.sh` resolves its own link (`readlink -f "$0"`), so installed as the README's `ln -s` in
   certbot's hooks folder it finds `deploy/.env`. New test: the hook run through a link from another folder copies the pair,
   restarts the servers and reloads web; it failed before the fix (`sed: can't read deploy/.env`, *measured*).
2. **B2 closed, option (a)**: called by certbot (no argument), the hook does nothing and logs one line unless
   `RENEWED_DOMAINS` names `WT_URL`'s host (127.0.0.1, compose's default, when `deploy/.env` has none); by hand with a
   directory, unchanged. Why not (b), `certbot reconfigure`: certbot's guide files it under "Certbot v2.3.0 and newer", and
   Debian 12 ships "certbot (2.1.0-4)" (packages.debian.org); (a) works with any certbot. Quoted: "any executable files found in
   /etc/letsencrypt/renewal-hooks/pre, /etc/letsencrypt/renewal-hooks/deploy, … will be run as pre, deploy, and post hooks
   respectively"; "the shell variable $RENEWED_DOMAINS will contain a space-delimited list of renewed certificate domains"
   (eff-certbot.readthedocs.io, *User Guide*, read 2026-12-06). New test: a renewal of another host's names leaves the pair and
   the services alone; it failed before the fix.
3. **Mutants**, all killed: drop `readlink -f` (2 failures); drop the check (1); a substring match (1); the check falls through (1).
4. **Minor**: m1 written in `deploy/README.md` §Renewal; m2, m3 left as found (harmless; the container's gap stays *not run*).
5. **Gate**: `scripts/gate.sh --quick` at `a985c55f9`: GATE OK in 676 s, browser steps run; skipped as the gate names them
   (ingest, native, stacks, DICOM, Firefox, nginx's check, the decoders' rebuild). Prerequisites installed first: wasm-pack,
   Python xxhash, the WASM client built, openjph and the xxh3 reference fetched.
6. **Fixtures and limits**: one cloud container, a stub docker and chown; certbot, nginx and a docker daemon not run.
7. **For the owner, in plain words**: the renewal script now works when installed the way the README says (it follows its own
   link back to the clone), and it only acts when the renewed certificate is the one for wt-pacs' address; any other site's
   certificate renewed on the same machine is ignored, with one line in certbot's log. The other way to get that, telling
   certbot to run the script for one certificate only, needs a certbot newer than Debian 12 ships, so the check lives in the
   script. Nothing changes in the server or the page. PR 500 stays a draft; a second review comes next.
