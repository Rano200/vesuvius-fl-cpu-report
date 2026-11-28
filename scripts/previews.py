# usage: previews.py TAG OUTDIR   (expects /tmp/fl/render/TAG/sv17.zarr, /tmp/fl/ink/TAG.tif, TAG_reverse.tif, TAG_blind.tif)
import sys, os, numpy as np, tifffile, zarr
from PIL import Image
tag, od = sys.argv[1:3]; os.makedirs(od, exist_ok=True)
ct = zarr.open(f'/tmp/fl/render/{tag}/sv17.zarr/0', mode='r'); mid = ct[ct.shape[0] // 2]
def wrap(img, W=2048, gap=6):
    h, w = img.shape[:2]; n = int(np.ceil(w / W))
    shp = (n * h + (n - 1) * gap, min(W, w)) + img.shape[2:]
    out = np.full(shp, 255, np.uint8)
    for i in range(n):
        seg = img[:, i * W:(i + 1) * W]; out[i * (h + gap):i * (h + gap) + h, :seg.shape[1]] = seg
    return out
def save(img, name):
    p = f'{od}/{tag}_{name}.png'; Image.fromarray(wrap(img)).save(p, optimize=True)
    if os.path.getsize(p) > 1.5e6:
        im = Image.open(p); im = im.resize((im.width // 2, im.height // 2)); im.save(p, optimize=True)
lo, hi = np.percentile(mid[mid > 0], [1, 99]) if (mid > 0).any() else (0, 255)
ctn = np.clip((mid.astype(float) - lo) / max(hi - lo, 1) * 255, 0, 255).astype(np.uint8)
save(ctn, 'ct_mid')
maps = {}
for k, suf in (('fwd', ''), ('rev', '_reverse'), ('blind', '_blind')):
    f = f'/tmp/fl/ink/{tag}{suf}.tif'
    if os.path.exists(f): maps[k] = tifffile.imread(f); save(maps[k], f'ink_{k}')
if 'fwd' in maps:
    best = maps['fwd'] if maps['fwd'].mean() >= maps.get('rev', maps['fwd']).mean() else maps['rev']
    ov = np.stack([ctn] * 3, -1).astype(float); a = best.astype(float)[..., None] / 255
    ov = ov * (1 - 0.6 * a) + np.array([255, 40, 0]) * 0.6 * a
    save(ov.astype(np.uint8), 'overlay')
