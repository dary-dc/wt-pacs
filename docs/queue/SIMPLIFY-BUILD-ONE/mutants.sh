# Each mutant of ingest.py's rule, against pair_contract_test.py and lossy_test.py; restores the file after each.
cd /home/user/wt-pacs; PY=/usr/bin/python3.13; B=ingest/.build; F=ingest/coded-frames/ingest.py
cp $F /tmp/claude-0/b/mut/orig.py
mut() { # NAME OLD NEW
  cp /tmp/claude-0/b/mut/orig.py $F
  $PY - "$2" "$3" <<'P'
import sys; p='ingest/coded-frames/ingest.py'; s=open(p).read(); assert sys.argv[1] in s, sys.argv[1]; open(p,'w').write(s.replace(sys.argv[1], sys.argv[2], 1))
P
  a=$(timeout 900 $PY ingest/coded-frames/pair_contract_test.py $B 2>&1 | grep -c '^FAIL')
  b=$(timeout 1500 $PY ingest/coded-frames/lossy_test.py $B 2>&1 | grep -c '^FAIL')
  echo "$1: pair_contract FAIL lines $a, lossy_test FAIL lines $b"
}
mut "M1 cut from 12, not 10" 'return not s.signed and s.stored > CUT_DEPTH' 'return not s.signed and s.stored > 12'
mut "M2 signed over 10 bits not refused" '    if bits > CUT_DEPTH:
        raise Refused' '    if False:
        raise Refused'
mut "M3 no ceiling at 16" '    if s.stored > MAX_BITS:' '    if False:'
mut "M4 the cut ignores the sign" 'return not s.signed and s.stored > CUT_DEPTH' 'return s.stored > CUT_DEPTH'
cp /tmp/claude-0/b/mut/orig.py $F
echo MUT-DONE
