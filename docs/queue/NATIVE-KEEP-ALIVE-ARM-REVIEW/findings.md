# NATIVE-KEEP-ALIVE-ARM-REVIEW: findings

Blind review of `claude/native-keep-alive-arm` at `1bd3aa49f` (draft PR 834 into `claude/native-first-version-phone-arm`,
whose tip `e57be3345` is the branch's merge base, so the merged tree is the branch's tree). Reviewed 2026-12-24 by a
session that wrote none of it. Container: 4 cores, Linux, no phone, no emulator, no lab host.

## What was rerun

| claim | rerun here | result |
| --- | --- | --- |
| 31 switch-client tests pass | `cargo test -p switch-client` at `1bd3aa49f` | 31 passed |
| the PING test kills `keep_alive_interval(None)` | mutant applied in `wire.rs` | `a_keep_alive_pings_a_silent_connection` FAILED; restored |
| `phone_test.py` holds `E-os-ka` to `E-os` but the flag | four mutants: `--zero-rtt` added to `E-os-ka`; `E-os-ka` dropped from `BOUND`; `KEEP_ALIVE_MS = 900`; `E-os-ka` on `--trigger stall` | all four killed |
| CI run 51673069305 is `a8dd1c378`, SHA-256 `7a3616ad…027ea9` | `gh api` run and artifact 17804271223 downloaded, `sha256sum`, `file` | head `a8dd1c378`, success; `7a3616ad74da107d6079c2ddd3e538c69e41a665222fdfd48886b8dada027ea9`; ELF aarch64, `/system/bin/linker64` |
| D1 and E-os are `09deceb9c`'s | `git diff 09deceb9c a8dd1c378 -- lab/switch-client/src` | only `main.rs`, `run.rs`, `wire.rs`: the flag, `tally`, `pings=` |
| the workflow follows *CI machines* | read | push to its own branch only, `contents: read`, no secret, actions pinned as `gate.yml`; differs from the first version's file by names only |
| line doc within 12 288 B; comment budget | gate's two steps on the tree | `docs/lines/native.md` 12 234 B; budget ok |
| Sitting 3's figures | recomputed | 108 cycles × 56 s = 101 min; 95 × 3/2 = 143 min; 72 × 16–33 MB + 36 × 34 MB = 2.4–3.6 GB |

## Attacked first: does `E-os-ka` differ from `E-os` by the keep-alive alone?

**Yes** (*stated from source*). `phone.py`: `ARMS["E-os-ka"] = ARMS["E-os"] + ["--keep-alive-ms", "1500"]`, bound as E-os,
no other branch of `phone.py` reads an arm's name (`BOUND` and `ARMS[arm]` only, lines 135–136). In the client, with the
flag absent, `client_config` now passes `TransportConfig::default()` explicitly, which is what `ClientConfig::new` gave
before (quinn-proto 0.11.19 `config/mod.rs:574`: "`transport: Default::default(),`"); `keep_alive_interval` is local, not
a transport parameter, so the server sees nothing different. The `end` row's new `pings=` field is the only other change
and is the same in both arms.

## Attacked second: does the interval's reason hold against the server's idle timeout?

The bound holds: the server builds its `TransportConfig` from `TransportTuning` (`server/src/transport/server.rs:296`),
which starts from `TransportConfig::default()` and sets an idle timeout only with `--max-idle-timeout-ms`; quinn-proto's
default is "`max_idle_timeout: Some(VarInt(30_000)),`" (`config/transport.rs:376`), the client's the same. 1.5 s is 20×
under the 30 s both peers negotiate down to. (Sitting 3's server, `up dbts_a1 --raw-quic` from the run sheet, was not
read here for an idle flag: scope.)

### M1. What the keep-alive buys after a change is overstated (theory, from source)

`native-migration.md` §5.3: "it bounds the quiet after a change, a fill's above all, where nothing is asked, to about
1.5 s before a packet leaves on the new path." quinn-proto 0.11.19 (patched tree as built) arms the timer only when a
packet is received: `on_packet_authenticated` → "`self.reset_keep_alive(now);`" (`connection/mod.rs:1946`), the only
caller of `reset_keep_alive` (`:2003–2008`), and the timer's firing sends one PING ("`Timer::KeepAlive => { … self.ping(); }`",
`:1205–1208`) and does not re-arm it. So the keep-alive sends **one** PING, 1.5 s after the last packet received, from
whatever socket is bound then. If the OS's signal comes more than 1.5 s after the old path's last packet, that PING left
on the dead path and none follows on the new one; if it comes sooner, the rebind's own PING (`local_address_changed`:
"`self.update_rem_cid(); self.ping();`", `:3116–3119`) has already left on the new path and its loss probes follow it.
Either way the keep-alive bounds nothing on the new path. The arm's prediction (a tie) survives and is firmer; the
sentence giving its reason is wrong, and the result's reading leans on it. Fix: §5.3 corrected in place, with the source
lines above.

### M2. The arm run is not the cell its own source names

The interval's source, `quic-part-levers.md` §1.6 (on `claude/native-transport-decision`), gives the keep-alive's case as
**C0** with it, not a move: "a keep-alive under the idle timeout would move C0 at its first PING", "the run that settles
it: C0 (`--mode none`) on a fill on Wi-Fi lost in the switch client's emulated run (`lab/switch-client/emulate.sh`), with
a keep-alive under the idle timeout, interleaved with C0 without it and with E-err", and its verdict that it adds to the
move-or-re-dial question "neither, with a keep-alive that lets the connection move by itself". That emulated cell has
no row and has never run; the flag it waited on now exists. Meanwhile the phone's arm is `E-os` with it, which the
branch's own reading of quinn predicts ties `E-os`: 1.2 GB of mobile data and about 48 min for an arm predicted from
source to show nothing, while the option §1.6 calls "the one most likely to change a move's outcome" goes untried. The
brief built what the amendment asked (`E-os` with a keep-alive), so this is not the worker's fault; it is the arm below
its best. Fix: run §1.6's emulated cell (free: no phone, no GB), and let its outcome choose N's keep-alive arm.

### m1. A test's doc comment split from its test

`run.rs` tests: the new test's two-line claim was inserted between `a_netlink_message_that_keeps_the_source_moves_nothing`'s
doc comment and that test, so the keep-alive test carries both claims and the netlink test none.

### m2. `phone_test.py` races on the fake adb's state file

`a_sigterm_with_wifi_off` polls `state.json` while the fake adb rewrites it with `write_text` (truncate, then write):
`json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` at `state(tmp)`. Seen 2 in 20 runs at
`1bd3aa49f`, 0 in 25 at `e57be3345` (one 4-core container; counts too small to tie it to the extra arm). The race is the
harness's, older than this branch; the gate does not run `phone_test.py`. Simplest fix: the fake adb writes a temporary
file and `os.replace`s it.

### m3. The test's "above the pace" omits the round trip

`phone_test.py` checks `PACE_MS < KEEP_ALIVE_MS`; the reason says above the pace *plus a round trip*. A clause in the
check's message, or the bound as written.

## Verdict

Not ready: M1 and M2 append NATIVE-KEEP-ALIVE-ARM-FIX and its review. The code is right for what it was asked (the flag,
the arm, the count, the build), and the fix keeps it; m1–m3 go with the fix as a clause each.
