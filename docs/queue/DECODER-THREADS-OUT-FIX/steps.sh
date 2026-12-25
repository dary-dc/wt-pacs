cd "$1"
r() { if out=$("$@" 2>&1); then echo "PASS $*"; else echo "FAIL $*"; echo "$out" | tail -4; fi; }
r bash scripts/comment_budget.sh
r bash -c 'for f in docs/lines/*.md; do n=$(wc -c <"$f"); (( n > 12288 )) && { echo "$f $n"; exit 1; }; done; true'
r python3 scripts/check_links.py
r bash client/transport/ts/build.sh
r node client/transport/ts/test/run.mjs
for t in client/decode/*.test.mjs client/transport/downloader.test.mjs client/transport/consumer.test.mjs; do r node $t; done
r bash client/scripts/check_worker_safe.sh
r bash -c "cd client/transport/ts && npx tsc -p tsconfig.check.json && npx tsc -p ../../contract/tsconfig.json"
r node client/contract/run.mjs
r bash client/contract/run_browser.sh dispatch downloader
