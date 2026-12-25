# What each link costs over a session

The page's frames through the shipped downloader, again and again to 1 GiB, over each link between the page and the
app beside the page's own WebTransport, with every process of the app sampled for processor time, memory and main
threads. The protocol, the results and their limits:
[`docs/app/evidence/link-total-cost.md`](../../docs/app/evidence/link-total-cost.md).

```bash
lab/link-total-cost/kit.sh SERIES.sbnd METADATA.json KIT        # GRADLE=, NDK=: the APK, both ABIs' server and relay, SHA256SUMS
lab/link-total-cost/android.sh KIT x86_64                       # a booted emulator; aarch64 on a phone
lab/link-total-cost/ios.sh SERIES.sbnd METADATA.json iOS-26-2   # macOS with Xcode
python3 -I lab/link-total-cost/read.py OUT SERIES.sbnd > rows.jsonl 2> verdict.json
python3 -B lab/link-total-cost/read_test.py
```

The workflow `.github/workflows/link-total-cost.yml` runs all of it on a push to `claude/link-total-cost` (`[setup]`:
one round of 256 MiB; `[android]` or `[ios]`: one system).
