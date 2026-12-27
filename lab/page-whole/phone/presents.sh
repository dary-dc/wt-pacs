#!/system/bin/sh
# Runs on the device: every second until STOP exists, SurfaceFlinger's last presents of PACKAGE's page layer (its
# SurfaceView if it has one, else its window), so a browser whose page the frame timeline does not see is counted too.
#   sh presents.sh STOP PACKAGE    lines: L <layer>, then dumpsys SurfaceFlinger --latency's (period; desired actual ready ns)
stop=$1 package=$2
while [ ! -e "$stop" ]; do
  layers=$(dumpsys SurfaceFlinger --list | grep -F "$package/" | grep -vE '^(Background|Bounds)|Splash|animation')
  layer=$(echo "$layers" | grep '^SurfaceView\[' | head -1)
  [ -n "$layer" ] || layer=$(echo "$layers" | head -1)
  echo "L $layer"
  [ -n "$layer" ] && dumpsys SurfaceFlinger --latency "$layer"
  sleep 1
done
