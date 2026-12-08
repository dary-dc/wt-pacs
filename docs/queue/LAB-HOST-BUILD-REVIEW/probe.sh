#!/usr/bin/env bash
# The review's probe job: host values in the forms a result could carry, each read back from what the runner committed.
echo "hostname=$(hostname) fqdn=$(hostname -f 2>/dev/null)"
echo "public=$LAB_PUBLIC_ADDR mapped=::ffff:$LAB_PUBLIC_ADDR port=$LAB_PUBLIC_ADDR:443 name=${LAB_NAME^^}"
echo "dashed=ip-${LAB_PUBLIC_ADDR//./-}.provider-pool"
echo "provider-in-word=${LAB_PROVIDER}-region-1"
echo "private=10.1.2.3 mapped6=::ffff:10.0.0.5"
echo "inside $RESULTS" ; mkdir -p "$RESULTS/$LAB_NAME"; echo hi > "$RESULTS/$LAB_NAME/at-$LAB_PUBLIC_ADDR.txt"
