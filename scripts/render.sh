#!/bin/bash
# usage: render.sh TAG [NSLICES]
T=$1; N=${2:-17}; S3=https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com
OUTZ=/tmp/fl/render/$T/sv$N.zarr
/usr/bin/time -v nice -n ${NICE:-0} /tmp/fl/bvc/bin/vc_render_tifxyz -v ${VOL:-$S3/PHerc0358/volumes/20250821151737-9.362um-1.2m-113keV-masked.zarr/} -g 0 --scale 1 -s /tmp/fl/render/$T/mesh \
  -n $N --slice-step 1 --flip-normals --zarr-output $OUTZ --pyramid false --cache-gb 6 --timeout 60 --log-path /tmp/fl/logs/render_$T.log > /tmp/fl/logs/render_${T}_stdout.log 2>&1
echo "RENDER_EXIT $? $(date -u +%T)" >> /tmp/fl/logs/render_${T}_stdout.log
