#!/bin/bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export LOT=Chevaliers
python -u monter.py 1:361
base=Chevaliers0001
sha256sum -c "$base.sha256"
split -d -b 8M "$base.mp4" part
stat -c '%n %s' part[0-9][0-9] >parts.txt
echo FIN
