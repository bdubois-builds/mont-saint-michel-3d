#!/bin/bash
# run.sh log blendfile|- script.py [args...] -- un seul Blender, nice/ionice, 2 threads, chien de garde
if pgrep -f 'blender-4.5.17-linux-x64/blender -b' >/dev/null; then echo "already running"; exit 1; fi
NEED=${NEED:-6500}
for i in $(seq 1 120); do
  avail=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo); load=$(cut -d' ' -f1 /proc/loadavg)
  if [ "$avail" -ge "$NEED" ] && awk -v l="$load" 'BEGIN{exit !(l<3)}'; then break; fi
  sleep 5
done
if [ "$avail" -lt "$NEED" ]; then echo "memoire insuffisante avail=$avail"; exit 2; fi
echo "pre avail=$avail load=$load"
log=$1; f=$2; s=$3; shift 3
export LP_NUM_THREADS=2 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
B=/workspace/msm-tools/blender-4.5.17-linux-x64/blender
if [ "$f" = "-" ]; then F=""; else F="$f"; fi
setsid nohup bash -c 'nice -n 19 ionice -c3 "$0" -b $1 --factory-startup --threads 2 --python-exit-code 1 --python "$2" -- "${@:4}" > "$3" 2>&1; echo "EXIT $?" >> "$3"' "$B" "$F" "$s" "$log" "$@" >/dev/null 2>&1 < /dev/null &
sleep 1
nohup /workspace/msm-pilot/tools/watchdog.sh >/dev/null 2>&1 &
echo launched
