#!/bin/bash
# Each mutant: file, sed expression, label. Expects the tests to fail.
cd /home/user/wt-pacs
m() { cp "$1" /tmp/mut.bak; sed -i "$2" "$1"; if cmp -s "$1" /tmp/mut.bak; then echo "NOT APPLIED: $3"; else
  if node client/viewer/dial-link.test.mjs >/dev/null 2>&1 && node client/viewer/list.test.mjs >/dev/null 2>&1; then echo "SURVIVED: $3"; else echo "killed: $3"; fi; fi; cp /tmp/mut.bak "$1"; }
m client/viewer/list.js 's/ && client === "ts" && / \&\& /' "dialPort: client condition dropped"
m client/viewer/list.js 's/client = "ts" }/client }/' "dialPort: no default for a file naming none"
m client/viewer/dial-link.js '/named !== undefined && named !== client/d' "checkDial: client line dropped"
m client/viewer/dial-link.js 's/if (named !== undefined && named !== client)/if (named !== client)/' "checkDial: file naming none refused"
m client/viewer/dial-link.js 's/key: new URL(url).href/key: url/' "cacheOf: key unparsed (7fb8182a8 reverted)"
