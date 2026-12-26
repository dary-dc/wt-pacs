# Copies from the socket to the screen

Each copy a frame takes past the socket, timed beside a plain copy of the same bytes in one worker, and the upload
from the decoder's own memory checked exact. The protocol, the results and their limits:
[`docs/app/evidence/copies-socket-to-screen.md`](../../docs/app/evidence/copies-socket-to-screen.md).

```bash
ROUNDS=5 SEED=20261225 node lab/copies-socket-to-screen/run.mjs SERIES.sbnd METADATA.json > rows.jsonl   # MUTANT=upload-offset|copy-shifted
python3 -I lab/copies-socket-to-screen/read.py rows.jsonl     # exit 1 when a frame was not exact
python3 -B lab/copies-socket-to-screen/read_test.py
```

The workflow `.github/workflows/copies-socket-to-screen.yml` runs it on a push to `claude/copies-socket-to-screen`.
