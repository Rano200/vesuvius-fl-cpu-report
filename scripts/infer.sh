#!/bin/bash
# usage: infer.sh INPUT_ZARR OUT_TIF LOG
T0=$(date +%s)
nice -n ${NICE:-0} /tmp/fl/inkenv/bin/python -m koine_machines.inference.infer "$1" /tmp/fl/models/reader-v3.pth "$2" --overlap 0.5 --blend-mode hann --direction both --num-workers 2 --no-compile > "$3" 2>&1
echo "INFER_EXIT $? wall $(( $(date +%s)-T0 ))s $(date -u +%T)" >> "$3"
