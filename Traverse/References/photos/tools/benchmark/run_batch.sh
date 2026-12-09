#!/bin/bash
# run_batch.sh spec.json log  -- un seul rendu à la fois, priorité minimale, 2 threads, chien de garde mémoire
if pgrep -f render_workbench.py >/dev/null; then echo "already running"; exit 1; fi
export LP_NUM_THREADS=2 OMP_NUM_THREADS=2
nice -n 19 ionice -c3 /workspace/msm-tools/blender-4.5.17-linux-x64/blender -b --factory-startup --threads 2 --python /workspace/msm-references/benchmark/tools/render_workbench.py -- "$1" > "$2" 2>&1 &
sleep 1
nohup /workspace/msm-references/benchmark/tools/watchdog.sh >/dev/null 2>&1 &
echo launched
