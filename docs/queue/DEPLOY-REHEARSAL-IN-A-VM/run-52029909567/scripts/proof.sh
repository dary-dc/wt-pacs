# A renewal as certbot makes one: a new leaf where CHAIN and KEY are, then the hook for CHAIN's lineage.
renew() {
  (cd "$R/ca" &&
    openssl req -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -subj /CN=viewer.test -keyout renewed.key -out renewed.csr 2>/dev/null &&
    openssl x509 -req -in renewed.csr -CA ca.pem -CAkey ca.key -CAcreateserial -days 2 -extfile ext.viewer -out renewed.crt 2>/dev/null &&
    cat renewed.crt ca.pem > "$CHAIN" && install -m 0600 renewed.key "$KEY")
  RENEWED_LINEAGE="$(dirname "$CHAIN")" /etc/letsencrypt/renewal-hooks/deploy/wt-pacs && healthy
}
# A team's report and an automated one, to $1, each answered $2.
send() {
  for from in team automated; do
    curl -sS -o /dev/null -w '%{http_code}\n' -H "Origin: https://$NAME" --data "{\"schema\":4,\"from\":\"$from\",\"visit\":\"rehearsal\"}" "$1" | grep -x "$2"
  done
}
# The reports kept: $1 lines in the server's day files, $2 in the visits.log nginx kept before the server did; none automated.
kept() {
  local day log
  for _ in $(seq 10); do
    day=$({ cat /var/lib/wt-pacs-reports/visits-*.log 2>/dev/null || :; } | wc -l); log=$({ cat /var/lib/wt-pacs-reports/visits.log 2>/dev/null || :; } | wc -l)
    [ "$day $log" = "$1 $2" ] && break; sleep 0.5
  done
  ls -ln /var/lib/wt-pacs-reports; stat -c '%u %a' /var/lib/wt-pacs-reports
  [ "$day $log" = "$1 $2" ] || { echo "FINDING kept: day files $day, visits.log $log; wanted $1, $2"; return 1; }
  if grep -q automated /var/lib/wt-pacs-reports/visits*.log 2>/dev/null; then echo "FINDING an automated visit kept"; return 1; fi
}
# What is running after a boot, before any command touches it.
came_back() {
  cat /proc/sys/kernel/random/boot_id; uptime -s
  for u in nginx docker ufw; do echo "$u $(systemctl is-enabled $u) $(systemctl is-active $u)"; done
  ufw status | head -n1
  docker ps -a --format '{{.Names}} {{.Image}} {{.Status}}'
  docker inspect -f '{{.Name}} restarts={{.RestartCount}} started={{.State.StartedAt}}' wt-pacs-server
  ls -l /srv/wt-pacs /srv/wt-pacs-wt
}
