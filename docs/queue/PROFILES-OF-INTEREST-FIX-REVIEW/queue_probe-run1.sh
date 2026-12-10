# Temporary (PROFILES-OF-INTEREST-FIX-REVIEW): appended to a cut copy of egress-profile_test.sh, so its namespaces and helpers hold.
q() { in_cli python3 "$here/queue_probe.py" "$@"; }
netem() { in_srv tc qdisc change dev wtp-s handle 7a72: netem "$@"; in_srv tc qdisc show dev wtp-s | grep netem; }
for rep in 1 2 3; do
echo "== round $rep"
echo "-- A. does limit count the delay line? 3000 at 10 Mbit/s (below the rate: no backlog), limit 50"
in_srv "$helper" apply far-40 120; netem delay 100ms rate 40mbit limit 50; echo "   delay 100ms: $(q 3000 1200 10)"
in_srv "$helper" apply clean-40 120; netem rate 40mbit limit 50; echo "   no delay:    $(q 3000 1200 10)"
echo "-- B. steady overload, 20000 at 46 Mbit/s (~4 s): late rtt is the full queue's sojourn"
in_srv "$helper" apply clean-40 120; echo "   clean-40 667:  $(q 20000 1200 46)"
in_srv "$helper" apply far-40 120; netem delay 100ms rate 40mbit limit 667; echo "   far-40 667:    $(q 20000 1200 46)"
in_srv "$helper" apply far-40 120; echo "   far-40 1000:   $(q 20000 1200 46)"
in_srv "$helper" apply deep-18 120; netem delay 23ms rate 18mbit limit 1200; echo "   deep-18 1200:  $(q 20000 1200 22)"
in_srv "$helper" apply deep-18 120; echo "   deep-18 1235:  $(q 20000 1200 22)"
echo "-- C. a burst of 1500 from idle"
in_srv "$helper" apply clean-40 120; echo "   clean-40 667:  $(q 1500 1200 0)"
in_srv "$helper" apply far-40 120; echo "   far-40 1000:   $(q 1500 1200 0)"
done
in_srv "$helper" clear
echo PASS
