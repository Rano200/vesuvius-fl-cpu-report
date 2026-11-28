#!/bin/bash
# usage: score_all.sh OUTDIR TAG...
OD=$1; shift; mkdir -p $OD
for T in "$@"; do
  /tmp/fl/inkenv/bin/python /tmp/fl/scripts/score.py /tmp/fl/render/$T/sv17.zarr /tmp/fl/ink/$T.tif /tmp/fl/ink/${T}_blindraw.tif $OD/score_${T}_fwd.json > /dev/null
  /tmp/fl/inkenv/bin/python /tmp/fl/scripts/score.py /tmp/fl/render/$T/sv17.zarr /tmp/fl/ink/${T}_reverse.tif /tmp/fl/ink/${T}_blindraw_reverse.tif $OD/score_${T}_rev.json > /dev/null
  cp /tmp/fl/ink/${T}_blindraw.tif /tmp/fl/ink/${T}_blind.tif
  /tmp/fl/inkenv/bin/python /tmp/fl/scripts/previews.py $T $OD/../previews
done
