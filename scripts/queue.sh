#!/bin/bash
Q=/tmp/fl/logs/queue.log
until grep -q FIT_EXIT /tmp/fl/logs/fit_b2.log; do sleep 20; done
echo "$(date -u +%T) b2 fit: $(grep FIT_EXIT /tmp/fl/logs/fit_b2.log)" >> $Q
CT_CZ=8,9 /tmp/fl/scripts/downstream.sh b2 /tmp/fl/fit/b2
echo "$(date -u +%T) f826 fit start" >> $Q
/tmp/fl/scripts/run_fit826.sh
echo "$(date -u +%T) f826 fit: $(grep FIT_EXIT /tmp/fl/logs/fit_f826.log)" >> $Q
CT_CZ=16 CT_ROOT=/tmp/fl/in826/ct2 CT_SHAPE_YX=2043 UMB=/tmp/fl/in826/umbilicus.json VOL=https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHerc0826/volumes/20250821151701-9.362um-1.2m-113keV-masked.zarr/ /tmp/fl/scripts/downstream.sh f826 /tmp/fl/fit/f826
echo "$(date -u +%T) QUEUE DONE" >> $Q
