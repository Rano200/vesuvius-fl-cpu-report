#!/bin/bash
# usage: downstream.sh LABEL FITDIR   (env: CT_CZ CT_ROOT CT_SHAPE_YX UMB VOL)
L=$1; CK=$(ls $2/*/checkpoint_fitted.ckpt | head -1); Q=/tmp/fl/logs/queue.log
echo "$(date -u +%T) $L export start" >> $Q
UMBP=${UMB:-/tmp/fl/in/umbilicus.json}
cd /tmp/fl/villa/spiral-fitting && .venv/bin/python -c '
import sys, torch; from pathlib import Path
import flatten_spiral_checkpoint as F
ck = F.load_checkpoint_cpu(sys.argv[1]); cfg = F._checkpoint_config(ck)
print(F._export_source_surface(ck, cfg, Path(sys.argv[2]), Path(sys.argv[3]), device=torch.device("cpu"), voxel_size_um=9.362, chunk_size=65536))
' "$CK" "$UMBP" /tmp/fl/export/$L > /tmp/fl/logs/export_$L.log 2>&1 || { echo "$L export FAILED" >> $Q; exit 1; }
(sha256sum $CK; stat -c '%s bytes' $CK) > /tmp/fl/export/${L}_ckpt.txt
cd /tmp/fl && /tmp/fl/villa/spiral-fitting/.venv/bin/python /tmp/fl/scripts/windings.py /tmp/fl/export/$L/spiral-checkpoint.tifxyz /tmp/fl/export/${L}_windings.json /tmp/fl/render $L > /tmp/fl/logs/windings_$L.log 2>&1 || { echo "$L windings FAILED" >> $Q; exit 1; }
MAIN=$(python3 -c "import json;print(' '.join('%s_w%03d'%('$L',w) for w in json.load(open('/tmp/fl/export/${L}_windings.json'))['main']))")
echo "$(date -u +%T) $L main: $MAIN" >> $Q
for T in $MAIN; do /tmp/fl/scripts/render.sh $T; tail -1 /tmp/fl/logs/render_${T}_stdout.log >> $Q; done
/tmp/fl/scripts/reader_main.sh $MAIN
/tmp/fl/scripts/score_all.sh /tmp/fl/scores/$L $MAIN
echo "$(date -u +%T) $L DONE" >> $Q
