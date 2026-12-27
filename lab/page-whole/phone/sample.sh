#!/system/bin/sh
# Runs on the device: every PERIOD seconds until STOP exists, the clock, then for each process whose name matches PATTERN
# (an extended regular expression) its stat and every thread's, and the device's processor line; at the end the sampler's
# own stat, whose children's time is its cost.
#   sh sample.sh STOP PERIOD PATTERN
#   lines: D <epoch ms> <uptime s> | P <pid> <name>, then the process's stat and its threads' | C <cpu line of /proc/stat> | M <stat>
stop=$1 period=$2 pattern=$3 tick=0 found=
while [ ! -e "$stop" ]; do
  echo "D $(date +%s%3N) $(cut -d' ' -f1 /proc/uptime)"
  # The process list every fourth tick, or while it is empty: a process's ticks are cumulative, so none is lost.
  if [ $((tick % 4)) -eq 0 ] || [ -z "$found" ]; then found=$(ps -A -o PID=,NAME= | grep -E " ($pattern)"); fi
  tick=$((tick + 1))
  echo "$found" | while read -r p name; do
    [ -n "$p" ] || continue
    echo "P $p $name"
    cat /proc/$p/stat /proc/$p/task/*/stat 2>/dev/null
  done
  echo "C $(head -1 /proc/stat)"
  sleep "$period"
done
echo "M $(cat /proc/$$/stat)"
