state: done
started: 2026-12-08 18:08 UTC
heartbeat: 2026-12-08 18:10 UTC
by: snQUHqR6
outputs: claude/lab-host-keep-chains at ce14808e2 (from claude/lab-host 89ec710c3): 8d631cd70 docs/design/lab-host.md §6 step 2 and §9's last row, ce14808e2 docs/lines/transport.md; no PR (the brief names none: RELEASE-V0-GATHER-3 takes the branch once reviewed); not merged
## Resume
Done. Next: LAB-HOST-SETUP-KEEP-CHAINS-REVIEW (by another session).
## Result
* **What changed.** §6 step 2 no longer writes `/etc/iptables/rules.v4` whole. It saves the file the image ships as
  `rules.v4.image` (once: a re-run keeps the first copy), then writes `rules.v4` as that file with the `*filter`
  table's `INPUT` and `FORWARD` policy lines and rules replaced by the block's own; every other chain, rule and table
  (`OUTPUT`, a provider's own chain, `*nat`) is kept as the image wrote it. No file at all: the block's rules alone.
  One `awk` (mawk-safe, Ubuntu's default) and no new file in `lab/`. §6 names why (VM-SETUP's deviation) and §9 holds
  the retraction as a dated row.
* **Dry run (measured, this container, iptables 1.8 nft and legacy present, `unshare -n`, root)**: the step's text cut
  from the page at 8d631cd70 (only `R=` pointed at a scratch path), run, then `iptables-save -t filter`:
  * a provider-like file (`*filter`: INPUT accept-then-REJECT, FORWARD REJECT, an `OUTPUT -d 169.254.0.0/16 -j
    LinkLocal` jump and a `LinkLocal` chain of three rules, made up here, no provider's file): after, INPUT DROP with
    the block's four rules, FORWARD ACCEPT and empty, the OUTPUT jump and the chain's three rules kept; `rules.v4.image`
    byte-identical to the input; a second run writes a byte-identical `rules.v4`.
  * **before** (the block at 89ec710c3, on the same file): the `LinkLocal` chain and the OUTPUT jump are gone: the
    failure VM-SETUP avoided by hand.
  * a stock-like file (`*nat` then an empty `*filter`): the block's rules; nat's own `INPUT` untouched.
  * no file: the block's rules alone.
* **Fixtures and limits.** Three hand-written rules files, one network namespace in a cloud container; not run on a host,
  not across a reboot (`netfilter-persistent` loading `rules.v4` at boot is unchanged from before, **theory** as it was),
  IPv6 (`rules.v6`) not touched by the block before or after. Gate: `scripts/check_links.py` and
  `check_personal_paths.sh` green; the rest not run (one Markdown file changed, no code).
* **For the owner, in plain words.** Your host's image came with a small firewall rule set of its own that lets the
  machine reach its provider's internal services, the boot disk among them. The setup script used to throw the whole file
  away and write its own, which could have cut the machine off from its disk at the next boot; during the setup this
  was avoided by hand. The script now keeps whatever the image ships and replaces only the two parts it owns (what may come
  in, and forwarding), keeping a copy of the original beside it. Nothing to decide; the next host gets this by default.
