state: done
started: 2026-12-08 18:07 UTC
heartbeat: 2026-12-08 18:13 UTC
by: TeTpRV57
outputs: claude/lab-host-scrub-dashed from claude/release-v0 4c45b8e42, tip b8aa922c1 (96f387634 M1, 760791b7b tests, b8aa922c1 page and line doc); not merged, no PR (the brief asks none)
## Resume
Done 2026-12-08 18:13 UTC. Next: LAB-HOST-SCRUB-DASHED-REVIEW reads b8aa922c1, then RELEASE-V0-GATHER-3 takes it.

## Result
1. **M1 fixed** (`lab/host/runner.py`, `reverse_dns_spellings`): every hidden address, the env's and `hostname -I`'s, is
   hidden also reversed under `in-addr.arpa`/`ip6.arpa` (Python's `reverse_pointer`) and, for IPv4, dashed (`ip-a-b-c-d`),
   as names matched anywhere. The new test failed before the fix (the dashed and reversed forms came back unchanged) and
   passes after; 5 mutants of the fix killed. The review's probe line `dashed=ip-…-pool` is now refused by the second pass.
2. **m1 moot**: no token, no credential helper since the deploy key (LAB-HOST-DEPLOY-KEY); nothing to erase.
3. **m2**: three tests for §2's claims (a job answered once over two passes, `nice -n 10`, links in $RESULTS skipped, over
   1 MiB withheld, a rebased result keeps `lab-host`, recovery prunes a crashed worktree). The review's 14 mutants
   re-run: 12 killed, 2 survive, both equivalent as the review said (`LAB_PRIVATE_ADDR`, also in `hostname -I`; `branch -a`).
   `--kill-after` alone stays untested (a test would wait 30 s), named in the page's §8.
4. **m3** corrected in place (§3 and its §9 row): a four-part version with parts under 256 reads as an address and, if
   global, withholds its result (fails closed). **m4**: §5's dispatch rule and §6's two registry lines quoted, re-read today
   from github/docs main (*Events that trigger workflows*, *Working with the Container registry*, *Configuring a package's
   access control and visibility*); §9 rows added.
5. **Checks**: runner_test (17 tests), scrub_test, comment budget, links, personal paths, lab absence: green. **Not run**:
   the whole gate (`--quick` stops at its prerequisites: no `wasm-pack` build of the client here); nothing of it touches
   these files. Fixtures: local bare repositories, made-up and documentation addresses (8.8.4.4, 10.0.0.5, 2001:db8::5);
   no host, no systemd, no GitHub. Limits: an IPv6 address dashed, or an IPv4 one zero-padded, is not hidden (not seen
   in reverse-DNS names here, **theory**).

**For the owner, in plain words.** The lab host's runner already removed your VM's name and address from every result,
but an address written with dashes (`ip-1-2-3-4`) or backwards (`4.3.2.1.in-addr.arpa`), as reverse-DNS names write it,
got through. Now it hides those too, so a job may look names up. The other review points are tests for promises the
page made, and two corrections to the page; nothing changes for you to do.
