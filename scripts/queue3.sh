#!/bin/bash
Q=/tmp/fl/logs/queue.log
for L in 73,72,68 67,66,65 64,63,62 61,60,59 58,57,56 55,54,53 52,51,50 49,48,47 46,45,44; do
  [ $(date -u +%H%M) -ge 1230 ] && break
  cd /tmp/fl && FORCE_WINDINGS=$L /tmp/fl/villa/spiral-fitting/.venv/bin/python /tmp/fl/scripts/windings.py /tmp/fl/export/source/spiral-checkpoint.tifxyz /tmp/fl/export/k_windings_${L//,/_}.json /tmp/fl/render k > /tmp/fl/logs/windings_k${L//,/_}.log 2>&1
  T=""; for w in ${L//,/ }; do T="$T k_w$(printf %03d $w)"; done
  for t in $T; do rm -rf /tmp/fl/render/$t/sv17.zarr /tmp/fl/render/$t/blind17.zarr; /tmp/fl/scripts/render.sh $t; done
  /tmp/fl/scripts/reader_main.sh $T
  /tmp/fl/scripts/score_all.sh /tmp/fl/scores/k $T
  echo "$(date -u +%T) K batch $L DONE" >> $Q
done
echo "$(date -u +%T) QUEUE3 DONE" >> $Q
