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
python3 -I lab/link-total-cost/wakes.py OUT SERIES.sbnd > wakes.jsonl 2> wakes-verdict.json   # main threads apart, posts, asks
python3 -I lab/link-total-cost/losses.py OUT > losses.jsonl 2> losses-verdict.json  # each asked frame's losses at both ends
CONGESTION_ROUNDS=5 lab/link-total-cost/android.sh KIT x86_64   # then `port` under the server's bbr and bbr-bound, OUT/congestion/
CONGESTION=bbr-bound ROUNDS=2 BUDGET_S=1380 OUT=phone lab/link-total-cost/android.sh kit aarch64   # the S23 sitting; again to resume
python3 -I lab/link-total-cost/table.py OUT SERIES.sbnd                  # the verdict table and the pass bar
CONGESTION_ARMS="bbr bbr-bound cubic-restart" ROUNDS=0 CONGESTION_ROUNDS=5 lab/link-total-cost/android.sh KIT x86_64   # those controllers only
python3 -B lab/link-total-cost/read_test.py && python3 -B lab/link-total-cost/wakes_test.py && python3 -B lab/link-total-cost/losses_test.py && python3 -B lab/link-total-cost/table_test.py
```

The arm `journal` (`ARMS=`) is the shared memory with a wake only for a reader asleep:
[`docs/native/evidence/ring-fewer-notices.md`](../../docs/native/evidence/ring-fewer-notices.md), run by
`.github/workflows/ring-fewer-notices.yml` on a push to `claude/ring-fewer-notices`.

The workflow `.github/workflows/link-total-cost.yml` runs all of it on a push to `claude/link-total-cost` (`[setup]`:
one round of 256 MiB; `[android]` or `[ios]`: one system).

The S23 sitting's kit and its dry run on an emulator from the kit alone: `.github/workflows/links-phone-kit.yml`, on a
push to `claude/links-phone-kit`; its steps, bar and budget:
[`docs/app/evidence/link-total-cost.md`](../../docs/app/evidence/link-total-cost.md) §The S23 sitting.
