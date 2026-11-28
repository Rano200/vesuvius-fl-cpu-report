#!/bin/bash
# usage: export_b.sh CKPT DEST LOG
cd /tmp/fl/villa/spiral-fitting
/usr/bin/time -v .venv/bin/python -c '
import sys, torch; from pathlib import Path
import flatten_spiral_checkpoint as F
ck = F.load_checkpoint_cpu(sys.argv[1]); cfg = F._checkpoint_config(ck)
print(F._export_source_surface(ck, cfg, Path(sys.argv[2]), Path(sys.argv[3]), device=torch.device("cpu"), voxel_size_um=9.362, chunk_size=65536))
' "$1" /tmp/fl/in/umbilicus.json "$2" > "$3" 2>&1
echo "EXPORT_EXIT $? $(date -u +%T)" >> "$3"
