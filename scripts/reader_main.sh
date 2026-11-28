#!/bin/bash
# usage: reader_main.sh TAG...   real + blind per tag, sequential
for T in "$@"; do
  /tmp/fl/scripts/infer.sh /tmp/fl/render/$T/sv17.zarr /tmp/fl/ink/$T.tif /tmp/fl/logs/infer_$T.log
  [ -d /tmp/fl/render/$T/blind17.zarr ] || /tmp/fl/inkenv/bin/python /tmp/fl/scripts/blind.py /tmp/fl/render/$T/sv17.zarr /tmp/fl/render/$T/blind17.zarr > /tmp/fl/logs/blind_$T.log 2>&1
  /tmp/fl/scripts/infer.sh /tmp/fl/render/$T/blind17.zarr /tmp/fl/ink/${T}_blindraw.tif /tmp/fl/logs/infer_${T}_blind.log
  echo "$T done $(date -u +%T)" >> /tmp/fl/logs/reader_progress.log
done
