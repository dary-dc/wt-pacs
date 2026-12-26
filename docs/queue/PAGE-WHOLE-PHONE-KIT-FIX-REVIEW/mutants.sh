#!/bin/bash
# usage: run.sh <kit dir>; applies each mutant to a copy of visits.py, runs visits_test.py, prints failing tests
src=$1/lab/page-whole/cost
declare -A M
M[i]='s/    if WANTS\[arm\] not in kinds:/    if False:/'
M[ii]='s/ or carried != native)/)/'
M[iii]='s/(not relay_port or carried < 1/(carried < 1/'
M[iv]='s/ + (\[\] if exact else \["not exact"\])//'
M[v]='s/void = \[\] if killed else proof(/void = proof(/'
w=$(mktemp -d -p /tmp/claude-0/mut); cp -r $1/lab $w/; d=$w/lab/page-whole/cost
echo "control: $(cd $d && python3 -m unittest visits_test 2>&1 | tail -1)"
for k in i ii iii iv v; do
  cp $src/visits.py $d/visits.py; sed -i "${M[$k]}" $d/visits.py
  n=$(diff $src/visits.py $d/visits.py | grep -c '^>')
  f=$(cd $d && python3 -m unittest visits_test 2>&1 | grep -E '^(FAIL|ERROR):' | sed 's/ (.*//' | tr '\n' ' ')
  echo "($k) lines changed: $n; failing: ${f:-NONE}"
done
