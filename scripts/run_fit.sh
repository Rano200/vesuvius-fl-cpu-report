#!/bin/bash
# usage: run_fit.sh NAME OVERRIDES_JSON
cd /tmp/fl/villa/spiral-fitting
export FIT_SPIRAL_DEVICE=cpu FIT_SPIRAL_OUT_DIR=/tmp/fl/fit/$1 FIT_SPIRAL_CONFIG_OVERRIDES="$(cat $2)" WANDB_MODE=disabled PYTHONUNBUFFERED=1
.venv/bin/python fit_spiral.py --inputs /tmp/fl/in/manifest.json --object-store /tmp/fl/in/empty.vcobj --object-store-author fl01 --cache /tmp/fl/cache 2>&1 | ts '%Y-%m-%dT%H:%M:%S' > /tmp/fl/logs/fit_$1.log
echo "FIT_EXIT ${PIPESTATUS[0]} $(date -u +%T)" >> /tmp/fl/logs/fit_$1.log
