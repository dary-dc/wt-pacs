# native-transport-change

The platform's own clients and our raw QUIC at a Wi-Fi loss on an Android emulator, cellular kept up:
[`docs/transport/evidence/native-transport-arms.md`](../../docs/transport/evidence/native-transport-arms.md) §12.
`.github/workflows/native-transport-change.yml` runs `plan.json`'s mode (`off`, `pilot`, `mutant`, `counted`).
Behaviour only: no time from it is a phone's.

| file | what it is |
| --- | --- |
| `app/` | the visit as an Android app (API 34+): `Visit` takes `arm` (`HE3`, `HE3-off`, `HE2`, `OK2`, `OKWS`), `host`, `end` (the fill's bytes), `last`, `limit_ms`, `mutate` (`migration-off`: HE3 built with migration disabled, still named HE3) as intent extras, fills frames `0..last`, re-asks what is owed after an error, and writes the switch-client's rows (`t_us event frame bytes note`) to logcat under `ntc` |
| `run.py` | the driver: a round is each arm's `plain` and `switch` visit in a seeded order; `NQR` and `NQM` are `lab/switch-client` (`reconnect`, `migrate`, `--trigger os`) from `adb shell`; Wi-Fi off when the client's row for frame 8's first byte arrives, back after the visit; `tcpdump` on the loopback each visit; a JSON line a visit |
| `wire.py` | a visit's pcap read: per server port the client ports, those that sent a QUIC Initial, and TCP SYNs |
| `summary.py` | §12.5's metrics, checks and rule, as markdown |
| `shape.sh` | the server's ports on the loopback at 20 Mbit/s (`tc`, as root) |
| `system_ca.sh` | the test CA into the emulator's system store (Android 14's APEX store too), for apps started after it |

```bash
python3 lab/native-transport-change/run.py --out visits.jsonl --end BYTES --cert-sha256 HEX --label pilot --rounds 1
python3 lab/native-transport-change/summary.py SERIES_DIR visits.jsonl
python3 lab/native-transport-change/wire_test.py && python3 lab/native-transport-change/summary_test.py && python3 lab/native-transport-change/run_test.py
```
