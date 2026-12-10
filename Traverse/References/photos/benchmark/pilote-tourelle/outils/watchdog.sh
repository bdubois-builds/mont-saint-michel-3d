#!/bin/bash
# Arrête Blender (lancé par msm-fix) si la mémoire disponible < 1,5 Go ou la charge > 7.
while pgrep -f 'blender-4.5.17-linux-x64/blender -b' >/dev/null; do
  avail=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)
  load=$(cut -d' ' -f1 /proc/loadavg | cut -d. -f1)
  if [ "$avail" -lt 1500 ] || [ "$load" -gt 7 ]; then
    echo "$(date +%T) KILL avail=$avail load=$load" >> /workspace/msm-pilot/work/watchdog.log
    pkill -9 -f 'blender-4.5.17-linux-x64/blender -b'
  fi
  sleep 2
done
