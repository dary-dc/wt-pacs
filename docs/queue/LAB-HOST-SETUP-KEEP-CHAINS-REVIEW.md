state: done
started: 2026-12-08 18:38 UTC
heartbeat: 2026-12-08 18:38 UTC
by: 5SefCeWL
outputs: findings in this file; claude/lab-host-keep-chains at 66b5fa085 (d4e714029 B1's fix, 66b5fa085 docs/lines/transport.md), the commit RELEASE-V0-GATHER-3 takes; no PR, not merged

## Resume

Done. Next: RELEASE-V0-GATHER-3 takes claude/lab-host-keep-chains at 66b5fa085.

## Findings

Scope: claude/lab-host-keep-chains at ce14808e2 against claude/lab-host 89ec710c3 (docs/design/lab-host.md §6 step 2 and §9,
docs/lines/transport.md); docs/queue/VM-SETUP.md for the deviation it answers. Read whole; the dry run re-run independently.

**B1 (blocker, fixed at d4e714029), the page described the host's provider.** §6 read "as the host's did: an `OUTPUT` chain for
the provider's link-local services, boot-volume iSCSI among them, whose removal can cut the instance off from its boot volume", and
§9's row "an outbound chain for its provider's link-local services". That chain, with those services and that warning, is one
provider's documented image default, so the sentence names the host's provider to anyone who searches it; the repository is public
and the queue's rule is nothing about any deployment host (LAB-HOST-DESIGN-REVIEW's B2 treated the provider the same way). Fix:
"A provider's image can ship chains of its own that the instance depends on, an `OUTPUT` chain among them; step 2 replaced the
file whole, removing them, until 2026-12-08 (§9)", and §9's row "an outbound chain of its own". The mechanism and the date stay.

**For the coordinator (not this row's to edit):** `docs/queue/VM-SETUP.md` lines 14 to 17 on this branch carry the same
description (the services, the boot volume, the provider's docs); the same rewording would do there.

**n1, an `INPUT` jump into the image's own chain is dropped with the rest of `INPUT`**, leaving that chain unreferenced (a
firewalld-like `INPUT_direct` in the dry run below). Intended (`INPUT` is the block's), harmless, unstated; no change asked.

No other finding. The awk matches `:INPUT `/`-A INPUT ` with the trailing space, so chains whose names start with INPUT or FORWARD
are kept; ours is printed before `COMMIT`, after the image's rules, and both back ends accept chain lines there (measured below);
the image's file is copied once, so a re-run rebuilds from the image and not from its own output.

## Result

* **Dry run (measured, this cloud container, root, `unshare -n`)**: §6 step 2 cut from the page at ce14808e2, only `R=` and
  the restore command pointed at scratch paths; run on 16 cells: {mawk 1.3.4, gawk} x {iptables-nft, iptables-legacy restore} x
  four files: a provider-like `*filter` (INPUT accept-then-REJECT, FORWARD REJECT, an OUTPUT jump into a two-rule chain, made up
  here), a stock-like file (`*nat` then an empty `*filter`), a `*filter` with an `INPUT_direct` chain and no final newline,
  and no file. Every cell: INPUT DROP with the block's four rules, FORWARD ACCEPT and empty, every other chain and rule kept as
  the image wrote it; `rules.v4.image` byte-identical to the input (empty with no file); a second run writes a byte-identical
  `rules.v4`. The author's three-file run is reproduced and widened.
* **Fixtures and limits**: four hand-written files, one network namespace; not run on a host or across a reboot; IPv6
  (`rules.v6`) untouched before and after; what `iptables-persistent`'s install writes on a fresh image is not checked.
  Gate: `scripts/check_links.py` and `check_personal_paths.sh` green at 66b5fa085; the rest not run (Markdown only).
* **For the owner, in plain words.** The change is right: the setup now keeps the firewall rules your host's image ships and
  replaces only the two parts it owns, and I re-ran it on four made-up rule files with both tools Ubuntu may use; it did the right
  thing every time and gives the same file when run twice. One sentence on the design page described the host's own rule in
  enough detail to tell a reader which provider it runs on; I reworded it to say only that an image can ship rules it depends on.
  Nothing to decide.
