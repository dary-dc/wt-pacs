state: done
started: 2026-12-07 21:56 UTC
heartbeat: 2026-12-07 22:03 UTC
by: NafgzcaE
outputs: claude/lab-host 916f67c68 (docs/design/lab-host.md corrected in place, §9 the retracted lines; docs/lines/transport.md §In flight); no PR (design for review); nothing built or deployed
## Resume
Done 2026-12-07 22:03 UTC. Nothing to resume. Next: LAB-HOST-DESIGN-FIX-REVIEW (a session that wrote neither), then LAB-HOST-BUILD.

## Result

1. **B1 closed**: the host's credential is a fine-grained token on a second public repository, `wt-pacs-lab`, alone (Contents
   read and write); the host fetches wt-pacs anonymously. Results go there; jobs stay on wt-pacs's `lab-host/jobs`. Chosen
   against a GitHub App (same reach, more machinery) and a deploy key (as safe there, born on the host; its sources not
   opened here). wt-pacs's rulesets and the Workflows question are no longer asked; Actions off on the results repository.
2. **B2 closed**: `kernel.sh` reports the upstream kernel version, nproc, MemTotal, the GSO/GRO lines without the interface's
   name; no hypervisor, DMI, CPU model or driver. The provider's name and the kernel flavour join the scrubber's list, case-insensitive.
3. **M1, M2 (a)-(f), n1-n4** each fixed in place: the token's value and `github_pat_` in the second pass; a name and certbot,
   the deploy's `.env` in a labrun-owned clone that deploy.sh checks out (fixed `-p wt-pacs`), noninteractive apt, the rules
   loaded before Docker exists, `read -rs`; the build marked cold (4 min 20 s the whole job); the image workflow's
   preconditions; 8765 reaches nothing with a certificate; the owner merges as recorded.
4. **Not opened**: docs.github.com was refused by this session's network (proxy 403; the fetch tool, ENOTFOUND). B1's choice
   rests on the quotes the review opened 2026-12-07; the App's and the deploy key's rows are marked theory for the fix's review.
   *Fixtures and limits*: none, nothing run on a host; the setup block is theory until a fresh host runs it.

**For the owner, in plain words.** The VM no longer holds any key to wt-pacs: it reads the code like any visitor, and
writes its results into a separate public repository, `wt-pacs-lab`, which you create (Actions switched off), with a
token that can touch that repository only. So a stolen VM can spoil lab results, not your code. The kernel report no
longer prints anything that names your provider. Setting up asks you for a DNS name pointing at the VM, for a certificate.
