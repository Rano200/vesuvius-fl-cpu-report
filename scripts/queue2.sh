#!/bin/bash
Q=/tmp/fl/logs/queue.log; P=/tmp/fl/inkenv/bin/python
until grep -q "QUEUE DONE" $Q; do sleep 20; done
# --- E5: PHerc0211 positive control
echo "$(date -u +%T) E5 0211 start" >> $Q
mkdir -p /tmp/fl/render/c211
/tmp/fl/scripts/infer.sh /tmp/fl/in211/sv.zarr /tmp/fl/ink/c211_full.tif /tmp/fl/logs/infer_c211_full.log
SEL=$(grep -m1 "Selected source layer indices" /tmp/fl/logs/infer_c211_full.log | sed 's/.*indices=\[\([0-9]*\),.*/\1/')
echo "$(date -u +%T) 0211 selected first layer $SEL" >> $Q
$P /tmp/fl/scripts/sublayers.py /tmp/fl/in211/sv.zarr /tmp/fl/render/c211/sv17.zarr ${SEL:-0} 17 >> $Q 2>&1
/tmp/fl/scripts/reader_main.sh c211
/tmp/fl/scripts/score_all.sh /tmp/fl/scores/c211 c211
echo "$(date -u +%T) E5 DONE" >> $Q
# --- E4a: mid-radius windings on the main band
cd /tmp/fl && FORCE_WINDINGS=71,70,69 /tmp/fl/villa/spiral-fitting/.venv/bin/python /tmp/fl/scripts/windings.py /tmp/fl/export/source/spiral-checkpoint.tifxyz /tmp/fl/export/mid_windings.json /tmp/fl/render mid > /tmp/fl/logs/windings_mid.log 2>&1
for T in mid_w071 mid_w070 mid_w069; do /tmp/fl/scripts/render.sh $T; done
/tmp/fl/scripts/reader_main.sh mid_w071 mid_w070 mid_w069
/tmp/fl/scripts/score_all.sh /tmp/fl/scores/mid mid_w071 mid_w070 mid_w069
echo "$(date -u +%T) E4a DONE" >> $Q
# --- E4b: 65-layer render of best main window (w077), centre 17 and offsets -8/+8
mkdir -p /tmp/fl/render/d65_w077; cp -r /tmp/fl/render/main_w077/mesh /tmp/fl/render/d65_w077/
/tmp/fl/scripts/render.sh d65_w077 65
for o in c:24 m8:16 p8:32; do n=${o%%:*}; s=${o##*:}; mkdir -p /tmp/fl/render/d65_$n
  $P /tmp/fl/scripts/sublayers.py /tmp/fl/render/d65_w077/sv65.zarr /tmp/fl/render/d65_$n/sv17.zarr $s 17 >> $Q 2>&1; done
/tmp/fl/scripts/reader_main.sh d65_c d65_m8 d65_p8
/tmp/fl/scripts/score_all.sh /tmp/fl/scores/d65 d65_c d65_m8 d65_p8
echo "$(date -u +%T) E4b DONE" >> $Q
echo "$(date -u +%T) QUEUE2 DONE" >> $Q
