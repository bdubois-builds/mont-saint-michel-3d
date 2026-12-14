#!/bin/bash
# Tue le rendu Blender lancé par ce benchmark si la mémoire disponible passe sous 1,5 Go ou si la charge dépasse 7.
while pgrep -f 'render_workbench.py' >/dev/null; do
  avail=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)
  load=$(cut -d' ' -f1 /proc/loadavg | cut -d. -f1)
  if [ "$avail" -lt 1500 ] || [ "$load" -gt 7 ]; then
    echo "$(date +%T) KILL avail=$avail load=$load" >> /workspace/msm-references/benchmark/work/watchdog.log
    pkill -9 -f 'render_workbench.py'
  fi
  sleep 2
done
