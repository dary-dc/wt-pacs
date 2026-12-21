# SPLIT-RUN-PROTOCOL-FIX-2-REVIEW: findings

Blind review, 2026-12-21, of `docs/transport/evidence/network-change.md` §7 on `claude/network-change-theory` at
`059adb62b` (PR 576; the change is `363ae8df5..059adb62b`), against `docs/queue/SPLIT-RUN-PROTOCOL-FIX-REVIEW/findings.md`,
§6 at the same commit and CLAUDE.md §Measurement, by a session that wrote neither §7 nor its fixes. The anchors' fields
were read in source: PR 590's `lab/session-survival/{switches.py,observe.js}` (`claude/phone-split-driver` at `7b7241f17`)
and PR 583's `lab/devices/phone_net.py` and `client/transport/downloader.js` (`claude/network-change-split-tools` at
`496f5881c`, and its tip `41066cd87`). Nothing was run but one script (the order's balance). Severity as before:
**blocker**, **major**, **minor**, **nit**.

## Scope of the change

`git diff --stat 363ae8df5 059adb62b`: §7 of the study (its first hunk at line 256, §7 opening at 253) and the codecs line
doc. §6 and measurements 1, 2 and 4 are unchanged in design: the only edits there are the records list, `T`'s definition
and the `online` count, which the first review's m1 and m2 asked for.

## Each finding's closure

| finding | closed? | checked |
| --- | --- | --- |
| M1 | closed | §7 "At Wi-Fi back": `t_on` = the `switches` entry with `action` `wifi-on`, `host_before_ms` on the phone's clock by C6's offset (`switches.py:179`, *source*: the entry holds `action`, `planned_s`, `at`, `host_before_ms`, `host_after_ms`); `t_default` = first `logcat` row after `t_on` whose `line` holds `Switching to new default network for:`, at `phone_ms` (`phone_net.py:24-30`, *source*: `{"source": "logcat", "phone_ms", "line"}`); `t_change` = first `change` row after `t_on` whose `link.type` differs (`observe.js:8-13`, *source*: `note("change", { link: link() })`, `link().type`); window `t_on` to `t_default` + 5 s, carried into the voids (line 366); early firing = a dial after `t_on` before `t_default`; C's session for 3 = first `dial` after `t_change`, and verdict 3 points to it (line 417). Every anchor names a field the tools write, dated before any round. |
| m1 | closed | page run named as PR 590's branch (PR 583 beneath it: `496f5881c` is an ancestor of `7b7241f17`); records list `fetch-done`/`fetch-failed`; `T` = end row's `at` − `fetch` row's `at`, paired by `url` (`observe.js:48-57`, *source*: all three rows carry `url`); C9 reads `fetch-failed`/`fetch-done`. |
| m2 | closed | `online` rows and their dials counted per switch; the re-check reads a dial on an `online` row as early firing (`downloader.js` at `496f5881c`: `addEventListener("online", networkChanged)`, *source*). |
| n1 | closed | recomputed by script over the ten orders: within rounds every ordered pair twice and every position twice; across the nine boundaries AA, CC, OO, RR, FF once each and OR, RF, FA, AC three times in all — exactly §7's clause (*derived*). |
| n2 | closed | `a`'s nominal value from `o_r`; scored `a` = the driver's stamp minus the last `askedAt` before it. |

## Blockers

None.

## Major

None.

## Minor

* **m1. The commit the page runs is not named, and PR 590's branch lacks PR 583's redial-budget fix.** §7 runs "PR 590's
  `claude/phone-split-driver` (PR 583 beneath it)". At `7b7241f17` that branch holds PR 583 at `496f5881c`; PR 583's tip
  `41066cd87` adds `56f32614f` (a successful idle re-dial gives the budget back), written 22:40 UTC, a minute before this
  fix, so the fix could not have seen it (*git*). The behaviour of `R`, one of the arms, differs between the two. Under paced
  asks a frame should give the budget back between switches, so the difference is probably immaterial here (*theory*, not
  checked), but which build an arm ran is a fixture: add to "What the tools owe before the run" that the round's page runs
  PR 590 rebuilt on PR 583's tip, named by commit in the rows' result, so `R` cannot lose to the budget defect the tools
  review found.
* **m2 (pre-existing, not this change's).** `ip` rows carry only `line` and the host's read time `host_ms`
  (`phone_net.py:52-53,77`, *source*); `ip -timestamp monitor` prints each event's phone-clock time as its own
  `Timestamp: … usec` line, so its own row, before the event (iproute2's behaviour, *theory*, not seen on this phone).
  `t_ip`, scored in measurement 1 against a 0.1 s prediction, does not say which of the two it reads; host read time carries
  adb's pipe lag and C6's offset. Name it (the preceding `Timestamp` row's time, on the phone's clock) before any round.
  `t_ip+` at Wi-Fi back is reported only and inherits the same answer.

## Nits

* **n1.** `t_ip+` "adds an address on the Wi-Fi interface": the first address added on Wi-Fi's return is likely the IPv6
  link-local, before DHCP's IPv4 (*theory*). Name the interface and the address (the one the server later sees), or say
  the first of any.
* **n2.** The `switches` entry already holds `at` on the page's clock (`switches.py:179`, read just before the command),
  so `t_on`, `t_cmd` and the scored `a` could be read without C6's offset; `host_before_ms` is also correct, with the
  offset's uncertainty. Either, said once.
* **n3.** At Wi-Fi lost, §7 still writes `t_change` on the row's `type`; the field is `link.type`, as the Wi-Fi back
  paragraph writes it.

## Each arm, on its merits (CLAUDE.md §Measurement)

Interleaved (Williams within rounds, the boundary imbalance stated), paired on `o_r`, one settle past the old session's
life, voids applied alike, and measurement 3 now anchored before any round: `C` is void, not a loss, when no
type-changing `change` comes in its window; a mobile-address session dialled before Android's own switch is the
implementation's loss; and `O` against `C` at Wi-Fi back compares the same switch and the same rows. No arm can lose to
the protocol as written; `R` could lose to its build until m1 names it. Where the host saturates is unchanged by this fix.
The run still waits on what §7 lists: the driver's per-round offset from ready, an advocate per option, the lab host
serving the page for measurement 2, and C1's logcat line being seen on the phone (read from AOSP only).

## For the owner, in plain words

The one real gap the last review found is closed: the moments that score "connect over Wi-Fi before letting go of mobile"
— when Wi-Fi was switched back on, when Android moved to it, when the browser said so, and which reconnect counts — are now
written down, each tied to a field the tools really record, before any phone round. I checked each against the tools' code
and recomputed the order's balance; both hold. Nothing blocks the run. Two small things are worth doing first: name the
exact build the page runs, because a fix to one option's reconnect landed on its branch a minute after this plan and the
driver's branch does not have it yet; and say which clock the "Wi-Fi address removed" time is read from, since it is
scored to a tenth of a second.
