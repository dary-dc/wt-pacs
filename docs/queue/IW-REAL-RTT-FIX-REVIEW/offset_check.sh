#!/bin/bash
# usage: offset_check.sh link_impair.py trace: starts the relay with --trace-offset-ms 70000 and reads the READY line's offset and epoch
li=$1; tr=$2
timeout 3 python3 -I "$li" --udp 45555:45556 --trace "$tr" --trace-offset-ms 70000 --control-port 45557 > /tmp/claude-0/sp/chk/r.log 2>&1
python3 -c "
import sys,time,re
l=open('/tmp/claude-0/sp/chk/r.log').read(); m=re.search(r'epoch=([0-9.]+) offset_ms=(\S+)',l)
print('READY offset_ms', m.group(2) if m else None)
"
