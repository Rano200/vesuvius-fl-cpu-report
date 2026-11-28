# POST-HOC (not pre-registered): share of valid pixels with P>0.5, real vs blind, per window and direction
import sys, json, numpy as np, tifffile, zarr, os
rows = []
for tag in sys.argv[2:]:
    ct = zarr.open(f'/tmp/fl/render/{tag}/sv17.zarr/0', mode='r'); valid = ct[ct.shape[0] // 2] > 0
    for d, suf in (('fwd', ''), ('rev', '_reverse')):
        r = tifffile.imread(f'/tmp/fl/ink/{tag}{suf}.tif'); b = tifffile.imread(f'/tmp/fl/ink/{tag}_blindraw{suf}.tif')
        hr = float((r[valid] > 127).mean()); hb = float((b[valid] > 127).mean())
        rows.append(dict(window=tag, dir=d, hi_real=hr, hi_blind=hb, ratio=(hr / hb if hb > 0 else None), n_valid=int(valid.sum())))
json.dump(rows, open(sys.argv[1], 'w'), indent=1)
for x in rows: print(f"{x['window']:10s} {x['dir']} real {x['hi_real']:.4f} blind {x['hi_blind']:.4f} ratio {x['ratio'] if x['ratio'] is None else round(x['ratio'],2)}")
