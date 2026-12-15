set -e
export LOT=ouest OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -u monter.py 372:624
sha256sum ouest0372.mp4
