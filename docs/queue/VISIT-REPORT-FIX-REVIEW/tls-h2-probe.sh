#!/bin/bash
# Renders the PR's template with TLS (listen 443 ssl + http2, as entrypoint.sh) on 8443, VISIT_REPORT on; probes over h1 and h2.
set -u
R=/home/user/vr; T=$(mktemp -d); mkdir -p $T/srv $T/reports $T/tmp
echo '<html></html>' > $T/srv/index.html
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout $T/key.pem -out $T/cert.pem -days 2 -nodes -subj /CN=localhost -addext subjectAltName=DNS:localhost,IP:127.0.0.1 2>/dev/null
VR=$(cat $R/deploy/nginx/visit-report.conf)
TLS="listen 8443 ssl http2; ssl_certificate $T/cert.pem; ssl_certificate_key $T/key.pem;"
python3 - "$R/deploy/nginx/wt-pacs.conf.template" "$T" "$TLS" > $T/default.conf <<'PY'
import sys,re
t=open(sys.argv[1]).read(); T=sys.argv[2]
v={"SERIES":"grey","EXACT_SERIES":"","TLS_LISTEN":sys.argv[3],"WT_ORIGINS":"https://127.0.0.1:1/","VISIT_REPORT":open("/home/user/vr/deploy/nginx/visit-report.conf").read()}
t=re.sub(r"\$\{(\w+)\}",lambda m:v.get(m.group(1),m.group(0)),t)
t=t.replace("/srv/wt-pacs",T+"/srv").replace("/studies/",T+"/studies/").replace("/reports/",T+"/reports/").replace("include      /etc/nginx/mime.types;","")
print(t)
PY
cat > $T/nginx.conf <<C
worker_processes 1; pid $T/nginx.pid; error_log $T/error.log;
events {}
http { access_log $T/access.log combined; client_body_temp_path $T/tmp; include $T/default.conf; }
C
/usr/sbin/nginx -p $T -c $T/nginx.conf -t 2>&1 | tail -1
/usr/sbin/nginx -p $T -c $T/nginx.conf
sleep 0.5
echo "T=$T"
