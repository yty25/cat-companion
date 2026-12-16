#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
master=${1:-../companion-chin30.blend}
"${BLENDER:-blender}" -b --factory-startup --disable-autoexec -t 1 "$master" --python-exit-code 1 -P web_coat.py
if [ -n "${2:-}" ]; then
  "${PYTHON:-python3}" audit.py --silk "$2"
else
  "${PYTHON:-python3}" audit.py
fi
