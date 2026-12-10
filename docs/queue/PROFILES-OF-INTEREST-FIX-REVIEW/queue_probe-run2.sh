# Temporary (PROFILES-OF-INTEREST-FIX-REVIEW): appended to a cut copy of egress-profile_test.sh, so its namespaces and helpers hold.
q() { in_cli python3 "$here/queue_probe.py" "$@"; }
split() { # the delay first, alone, then the rate and queue as its child: $1 delay, $2 child qdisc and arguments
  in_srv "$helper" apply clean-40 120
  in_srv tc qdisc change dev wtp-s handle 7a72: netem delay "$1" limit 100000
  in_srv tc qdisc add dev wtp-s parent 7a72:1 handle 7a73: $2 || echo "   (refused: $2)"
  in_srv tc qdisc show dev wtp-s | grep -E "netem|7a73" | tr '\n' ';'; echo
}
for rep in 1 2; do
echo "== round $rep"
for c in "1500 1200 0" "20000 1200 46"; do
  echo "-- $c (n bytes Mbit/s; 0 = a burst from idle)"
  in_srv "$helper" apply clean-40 120; echo "   clean-40 667:            $(q $c)"
  in_srv "$helper" apply far-40 120; echo "   far-40 1000 (as pushed): $(q $c)"
  split 100ms "netem rate 40mbit limit 667"; echo "   split, child netem 667:  $(q $c)"
  split 100ms "tbf rate 40mbit burst 1600 limit 1000000"; echo "   split, child tbf 1 MB:   $(q $c)"
done
done
in_srv "$helper" clear
echo PASS
