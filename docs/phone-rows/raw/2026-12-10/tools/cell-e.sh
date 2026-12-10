#!/usr/bin/env bash
# Step e of the cellular sitting: migration-official §5, 8 rounds on usb_cine. Host server on UDP 4434 for the step only.
R=/home/dardev/phone-round-2026-12; . $R/env; A=/home/dardev/opt/platform-tools/adb; HOST=${HOST:?HOST: the lab host name, from the private notes}; IP=$(getent hosts "$HOST" | awk '{print $1; exit}')
M=$ROWS/migration; mkdir -p $M; cd $R/wt-migration-official || exit 1
echo "$(date -u +%T) host server starting"
ssh ubuntu@$IP "cd /tmp && sudo rm -f /tmp/path.jsonl && sudo sh -c 'echo \$\$ > /tmp/mig.pid; exec env WTPACS_PATH_TELEMETRY=1 WTPACS_PATH_TELEMETRY_MS=200 WTPACS_PATH_TELEMETRY_PATH=/tmp/path.jsonl ./series-server-telemetry --port 4434 --series /srv/wt-pacs/studies/usb_cine.sbnd --cert-pem /etc/wt-pacs/tls/cert.pem --key-pem /etc/wt-pacs/tls/key.pem'" > $R/logs/cell/e-host.log 2>&1 &
trap 'ssh ubuntu@$IP "sudo kill -INT \$(cat /tmp/mig.pid) 2>/dev/null"; kill $DEV 2>/dev/null' EXIT
for i in $(seq 1 30); do grep -q -i "ready" $R/logs/cell/e-host.log && break; sleep 1; done
grep -i -m1 "ready" $R/logs/cell/e-host.log >/dev/null || { echo "STOP: the host server is not ready"; tail -5 $R/logs/cell/e-host.log; exit 1; }
echo "$(date -u +%T) host server ready"
$A shell svc wifi enable; $A shell svc data enable; sleep 6
OPENSSL="podman run --rm -i -v $R:$R:z -w $R/wt-migration-official localhost/rust openssl" python3 server/dev-server.py --port 8792 > $R/logs/cell/e-devserver.log 2>&1 & DEV=$!
$A reverse tcp:8792 tcp:8792; for i in $(seq 1 30); do curl -fs -o /dev/null http://127.0.0.1:8792/wt/dev-transport.json && break; sleep 1; done; curl -fs http://127.0.0.1:8792/wt/dev-transport.json >/dev/null || { echo "STOP: the page server does not answer"; tail -3 $R/logs/cell/e-devserver.log; exit 1; }
p=$($A shell date +%s%3N | tr -d '\r'); h=$(ssh ubuntu@$IP date +%s%3N); echo "clocks: phone $p host $h diff $((p-h)) ms" | tee $M/clocks.txt
[ ${p#-} -gt 0 ] && [ $(( (p-h) < 0 ? h-p : p-h )) -le 2000 ] || { echo "STOP: clocks differ over 2 s"; kill $DEV; exit 1; }
echo "$(date -u +%T) handover run"
python3 -u $R/handover_am.py run --base http://localhost:8792 --out $M/handover.jsonl --rounds 8 --fill 64 --pace 937 </dev/null
echo "$(date -u +%T) handover exit $?"
ssh ubuntu@$IP 'sudo kill -INT $(cat /tmp/mig.pid)'; sleep 3; wait %1 2>/dev/null
scp -q ubuntu@$IP:/tmp/path.jsonl $M/path.jsonl && python3 lab/session-survival/handover.py summary $M/handover.jsonl $M/path.jsonl > $M/summary.txt 2>&1; cat $M/summary.txt
kill $DEV; $A reverse --remove tcp:8792; $A forward --remove tcp:9222
echo "$(date -u +%T) done"
