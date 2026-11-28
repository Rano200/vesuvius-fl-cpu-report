#!/bin/bash
Q=/tmp/fl/logs/queue.log
until grep -q "QUEUE4 DONE" $Q; do sleep 15; done
run() { # LABEL EXPORT CT_CZ LIST
  cd /tmp/fl && CT_CZ=$3 FORCE_WINDINGS=$4 /tmp/fl/villa/spiral-fitting/.venv/bin/python /tmp/fl/scripts/windings.py $2 /tmp/fl/export/$1_windings_${4//,/_}.json /tmp/fl/render $1 > /tmp/fl/logs/windings_$1${4//,/_}.log 2>&1
  T=""; for w in ${4//,/ }; do T="$T $1_w$(printf %03d $w)"; done
  for t in $T; do /tmp/fl/scripts/render.sh $t; done
  /tmp/fl/scripts/reader_main.sh $T
  /tmp/fl/scripts/score_all.sh /tmp/fl/scores/$1 $T
  echo "$(date -u +%T) $1 batch $4 DONE" >> $Q
}
[ $(date -u +%H%M) -lt 1230 ] && run k /tmp/fl/export/source/spiral-checkpoint.tifxyz 14 13,12,11,10
for L in 118,117,116 115,114,113 112,111,110 109,108,107 106,105,104 103,102,101; do
  [ $(date -u +%H%M) -ge 1230 ] && break
  run kb2 /tmp/fl/export/b2/spiral-checkpoint.tifxyz 8,9 $L
done
echo "$(date -u +%T) QUEUE5 DONE" >> $Q
