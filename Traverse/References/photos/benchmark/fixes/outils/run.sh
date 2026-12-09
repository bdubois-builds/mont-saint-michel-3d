#!/bin/bash
# run.sh log blendfile|- script.py [args...]  -- un seul Blender à la fois, nice/ionice, 2 threads, chien de garde
if pgrep -f 'blender -b' >/dev/null; then echo "already running"; exit 1; fi
log=$1; f=$2; s=$3; shift 3
export LP_NUM_THREADS=2 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
B=/workspace/msm-tools/blender-4.5.17-linux-x64/blender
if [ "$f" = "-" ]; then F=""; else F="$f"; fi
nice -n 19 ionice -c3 $B -b $F --factory-startup --threads 2 --python-exit-code 1 --python "$s" -- "$@" > "$log" 2>&1 &
sleep 1
nohup /workspace/msm-fix/tools/watchdog.sh >/dev/null 2>&1 &
echo launched
