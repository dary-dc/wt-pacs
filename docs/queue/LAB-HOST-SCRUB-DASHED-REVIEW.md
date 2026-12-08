state: done
started: 2026-12-08 18:34 UTC
heartbeat: 2026-12-08 18:37 UTC
by: yonjnvHS
outputs: findings here; read claude/lab-host-scrub-dashed at b8aa922c1 (from claude/release-v0 4c45b8e42); its mutants and probe in
  docs/queue/LAB-HOST-SCRUB-DASHED-REVIEW/ (mutate.py, probe.py); nothing pushed to the branch (no blocker)
## Resume
Done 2026-12-08 18:37 UTC. **No blocker.** Next: RELEASE-V0-GATHER-3 takes `claude/lab-host-scrub-dashed` at b8aa922c1.
m1 and m2 below are for the coordinator to queue or leave; neither blocks the setup or the gather.

## Result
1. **M1 closed.** `hidden_values` adds, for every hidden address (the env's and `hostname -I`'s), `reverse_pointer` and, for
   IPv4, the dashed form, as names matched anywhere. Revert and see: with `claude/release-v0`'s `runner.py` under the
   branch's tests, the new test fails and the other 16 pass (**measured**). The review's probe line
   `dashed=ip-8-8-4-4.provider-pool` is refused by the second pass (asserted in the test).
2. **Mutants** (`mutate.py`, each alone, `pytest -x` on `runner_test.py`): LAB-HOST-BUILD-REVIEW's 14 give 12 killed and the
   2 survivors the build's status names (`LAB_PRIVATE_ADDR`, `branch -a`), both equivalent as argued there: the author's claim holds.
   Seven of mine, all killed: no respelling at all, no dashed form, no reversed form, no `ip6.arpa` form, only global
   addresses respelled, names matched case-sensitively, the token prefix not refused.
3. **m2 of the build's review** (claims with no test): the three new tests cover answered-once, `nice -n 10`, links skipped,
   1 MiB, the rebase's identity and the prune; `--kill-after` is left untested and the page's §8 now says so. Read, sound.
4. **m3, m4**: the page's §3 version-string line corrected in place with a §9 row; §5's three quotes match LAB-HOST-BUILD-REVIEW's
   text, which read them from `github/docs` main on 2026-12-08 (not re-fetched here).
5. **Checks run here**: `runner_test.py` 17/17, `scrub_test.py`, comment budget, `check_links.py` (0 unresolved),
   personal paths: green. **Not run**: the whole gate (no browser build here; the diff touches only `lab/host/` and two docs).

**Minor, not blocking (theory, shown with made-up values by `probe.py`):**
* **m1: a reversed dotted address without its `.in-addr.arpa`** (`static.10.0.0.1.provider` for a public `1.0.0.10`) passes
  both passes when the reversal is not global: about 1 public address in 256 (last octet 10), more with 172.16/12, 192.168/16,
  127/8 and 100.64/10. When the reversal is global the second pass withholds it (fails closed). Fix: add the reversed dotted
  form as a name too, one line beside the dashed one. Same scope as M1: `kernel.sh`, `health.sh`, `deploy.sh` print no
  reverse-DNS name.
* **m2: the page claims the respellings without their limits.** A zero-padded dashed form (`host-001-000-000-010`) and an
  IPv6 one dashed (`2001-db8--5`) pass, as the build's status says; §3 of `docs/design/lab-host.md` should name these and m1.
* n1: a dashed form masks any longer number containing it (`10-0-0-50`): over-masking only, stated on the page.

Fixtures: local bare repositories, the tests' made-up values (8.8.4.4, 10.0.0.5, 2001:db8::5) and the probe's (1.0.0.10);
no host, no systemd, no GitHub. Line doc: `docs/lines/transport.md` on the branch already owes this review; the gather records it.

**For the owner, in plain words.** The fix does what it says: your lab machine's address no longer slips out of a result
when a tool writes it with dashes or backwards with `in-addr.arpa`, and the tests catch it if someone breaks that again.
Two narrow gaps remain, both only for jobs that look up names, which no job script does today: an address written backwards
without the `in-addr.arpa` ending, or padded with zeros, can still get through in a few cases. A one-line fix closes the
first; nothing here needs you.
