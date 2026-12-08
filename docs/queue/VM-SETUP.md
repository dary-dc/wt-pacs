state: done
started: 2026-12-08 16:54 UTC
heartbeat: 2026-12-08 18:08 UTC
by: the coordinator's local session (SSH to the lab host)
outputs: the lab host set up by docs/design/lab-host.md §6 (claude/lab-host 89ec710c3), steps 1-7; nothing committed but this file
## Resume
Done. Next: HOST-FIRST-RUN (the first jobs on `lab-host/jobs`: deploy.sh at an imaged commit, health.sh, kernel.sh).
The filled block and its step files stay in root's home on the host; the runner is updated by hand as §6 step 7 says.
## Result
* Values filled and quoted (LAB-HOST-BUILD-REVIEW n5). BUILD is 89ec710c3, the commit LAB-HOST-DEPLOY-KEY-REVIEW read
  (its only change over ff953f53c is docs/lines/transport.md). FIRST is `dbts_b1-q8-g8`, as deploy/README.md writes it.
  PROVIDER spelled as the DMI strings spell it; the kernel flavour is the provider's name too (both on the scrub list).
* Step 1: packages installed. Step 2: the INPUT and FORWARD rules as the block writes them, loaded; SSH kept.
  **Deviation, confirmed by the coordinator 2026-12-08**: the image's own outbound chain kept; the block would have replaced
  it (the provider's chain for its link-local services, boot-volume iSCSI among them, whose removal its docs warn can cut
  the instance off from its boot volume). The image's saved file is kept beside the new one. The block's step 2 should say
  so for a provider image that ships such a chain.
* Step 3: Docker 29.1.3, compose 2.40.3; `labrun` in `docker`; the clone and the runner's worktree at 89ec710c3. The
  package download ran at about 70 kB/s from the distribution's mirror (21 min for 88.6 MB): not the host's uplink.
* Step 4 to the `read`: GitHub's host key pinned, its fingerprint check passed; `.ssh` 0700, config and key 0600, labrun's;
  `ssh -G` reads the key, StrictHostKeyChecking yes, UpdateHostKeys no; outbound SSH reaches GitHub and is refused for
  the key (not yet added), so the pin and the path hold.
* Step 4b: the deploy key added on GitHub (write, fingerprint checked against the host's file); the results branch cloned
  over SSH as `labrun`.
* Step 5: the runner's env file, `labrun`'s, 0600, in a 0700 directory.
* Step 6: certificate issued by Let's Encrypt for the host's name by certbot standalone (expires in 90 days); TLS_DIR's
  pair, key 0600 owned by 10001; `deploy/.env` written in the src clone (git status clean: ignored); the renewal hook linked.
* Series: `dbts_b1`, `dbts_b1-q8-g8` (FIRST, its `exactSeries` is dbts_b1) and `usb_cine`, public fixtures (EA1141 and
  BUVFM, CC BY 4.0), copied from the demo set built at c5b811b9b on 12-03 (the bundle format is unchanged at 89ec710c3:
  only the writer's fsync differs); SHA-256 checked after the copy; root's, `chmod -R a+rX`; 132 MB.
* Step 7: `wt-pacs-lab` enabled and active, no restart; passes every minute (both clones fetched each pass); no
  "pass failed" in the journal after 3 minutes. No jobs branch exists yet, so no job ran and nothing was pushed.
* Not run (not in the block): the deploy itself. The first `deploy.sh <commit>` job (the images exist at
  claude/release-v0's 30a70d337) is HOST-FIRST-RUN's, as are `health.sh` and `kernel.sh`.
Fixtures and limits: one host, fresh Ubuntu 24.04, 2 vCPU, about 1 GB of memory and 2 GB of swap.
