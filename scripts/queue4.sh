#!/bin/bash
Q=/tmp/fl/logs/queue.log
until grep -q "QUEUE3 DONE" $Q; do sleep 15; done
for L in 43,42,41 40,39,38 37,36,35 34,33,32 31,30,29 28,27,26 25,24,23 22,21,20 19,18,17 16,15,14; do
  [ $(date -u +%H%M) -ge 1230 ] && break
  cd /tmp/fl && FORCE_WINDINGS=$L /tmp/fl/villa/spiral-fitting/.venv/bin/python /tmp/fl/scripts/windings.py /tmp/fl/export/source/spiral-checkpoint.tifxyz /tmp/fl/export/k_windings_${L//,/_}.json /tmp/fl/render k > /tmp/fl/logs/windings_k${L//,/_}.log 2>&1
  T=""; for w in ${L//,/ }; do T="$T k_w$(printf %03d $w)"; done
  for t in $T; do /tmp/fl/scripts/render.sh $t; done
  /tmp/fl/scripts/reader_main.sh $T
  /tmp/fl/scripts/score_all.sh /tmp/fl/scores/k $T
  echo "$(date -u +%T) K batch $L DONE" >> $Q
done
echo "$(date -u +%T) QUEUE4 DONE" >> $Q
