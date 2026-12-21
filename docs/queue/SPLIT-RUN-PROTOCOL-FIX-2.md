state: done
started: 2026-12-21 22:39 UTC
heartbeat: 2026-12-21 22:41 UTC
by: xAmfrUbs
outputs: claude/network-change-theory 059adb62b, PR 576 (draft, not merged)

## Resume

2026-12-21 22:40 UTC: 22:50 UTC: claimed; read the findings, §7 at 363ae8df5, switches.py/observe.js at 7b7241f17, phone_net.py at 496f5881c. Next: M1 anchors in §7 (Derived per switch, voids, re-check), then m1, m2, n1, n2; push to claude/network-change-theory.
2026-12-21 22:39 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: `docs/transport/evidence/network-change.md` §7 on `claude/network-change-theory` at `059adb62b` (PR 576), documents only, not merged; dated before any round.
M1 (Wi-Fi back anchors), from SPLIT-RUN-PROTOCOL-FIX-REVIEW: `t_on` = the driver row's `switches` entry with `action` `wifi-on` (`host_before_ms` on the phone's clock by C6's offset), `ip` row adding the Wi-Fi address (`t_ip+`) beside it; `t_default` = first `logcat` row after `t_on` holding `Switching to new default network for:` (`phone_ms`); `t_change` = first `change` row after `t_on` whose `link.type` differs; window `t_on` to `t_default` + 5 s; early = a dial after `t_on` before `t_default`, so a mobile-address session of `C` dialled then is the implementation's loss; `S` there reported, not scored; C's session = first `dial` after `t_change`.
Field names checked against `claude/phone-split-driver` at `7b7241f17` (switches.py, observe.js) and `claude/network-change-split-tools` at `496f5881c` (phone_net.py), source only.
m1: page run named as PR 590's branch (contains PR 583); records list `fetch-done`/`fetch-failed`; `T` = end row's `at` − `fetch` row's `at`; C9 reads `fetch-failed`/`fetch-done`.
m2: `online` rows and their dials counted per switch (`downloader.js:905-907`), and read by the re-check as early firing.
n1: Williams balance across the nine round boundaries rechecked by script (each arm follows itself once; O→R, R→F, F→A, A→C thrice), one clause. n2: `a` nominal vs scored (driver stamp minus last `askedAt`).
Measurements 1, 2, 4 unchanged in design; §6 untouched. `scripts/check_links.py`: no new unresolved (one pre-existing in docs/av1/queue.md). Gate not run: documents only. Codecs line updated.
For the owner, in plain words: the timing marks for "Wi-Fi comes back" are now written down before any phone round, each tied to a field the tools actually record, so the answer to "connect over Wi-Fi before letting go of mobile" cannot be shaped after the data exists. The smaller notes are folded in. The run still waits on the driver's per-round offset, an advocate per option and the lab host serving the page.
