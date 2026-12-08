state: started (waiting: the deploy key on GitHub)
started: 2026-12-08 16:54 UTC
heartbeat: 2026-12-08 17:40 UTC
by: the coordinator's local session (SSH to the lab host)
outputs: the lab host, steps 1-4a of docs/design/lab-host.md §6 (claude/lab-host 89ec710c3); nothing committed but this file
## Resume
Stopped at §6 step 4's `read`: the deploy key's public line is printed and waits to be added on GitHub (wt-pacs, Settings,
Deploy keys, write access). The block's filled copy and its steps, split at that `read`, are in root's home on the host
(`wt-pacs-setup/steps/{4b,5,6,7}.sh`, each with step 1's values). Once the key is added, run 4b (the results clone over
SSH), 5, 6 (certificate, deploy values; then the series into STUDIES), 7 (the runner). Step 6's deploy and step 7's first
`deploy.sh` job need the images, which exist only after RELEASE-V0-GATHER-2's image workflow run.
## Result (so far)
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
Fixtures and limits: one host, fresh Ubuntu 24.04, 2 vCPU, about 1 GB of memory and 2 GB of swap.
