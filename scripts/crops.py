import numpy as np, tifffile, zarr, os
from PIL import Image
od = 'previews'
cands = []
for tag in ['main_w078', 'main_w077', 'main_w076']:
    ct = zarr.open(f'/tmp/fl/render/{tag}/sv17.zarr/0', mode='r')[8]
    for suf in ('', '_reverse'):
        P = tifffile.imread(f'/tmp/fl/ink/{tag}{suf}.tif'); hi = ((P > 127) & (ct > 0)).sum(0)
        cs = np.concatenate([[0], np.cumsum(hi)])
        for a in range(0, P.shape[1] - 1024, 64): cands.append((cs[a + 1024] - cs[a], tag, suf, a))
cands.sort(reverse=True); picked = []
for c in cands:
    if all(not (c[1] == p[1] and abs(c[3] - p[3]) < 1024) for p in picked): picked.append(c)
    if len(picked) == 4: break
for i, (score, tag, suf, a) in enumerate(picked):
    ct = zarr.open(f'/tmp/fl/render/{tag}/sv17.zarr/0', mode='r')[8][:, a:a + 1024].astype(float)
    v = ct[ct > 0]; lo, hi = (np.percentile(v, [1, 99]) if v.size else (0, 255))
    ctn = np.clip((ct - lo) / max(hi - lo, 1) * 255, 0, 255).astype(np.uint8)
    P = tifffile.imread(f'/tmp/fl/ink/{tag}{suf}.tif')[:, a:a + 1024]
    img = np.concatenate([ctn, np.full((8, 1024), 255, np.uint8), P], 0)
    Image.fromarray(img).save(f'{od}/crop{i+1}_{tag}{suf or "_fwd"}_x{a}.png', optimize=True); print(i + 1, tag, suf, a, int(score))
# mosaic: each main window's best-direction ink map downsampled to 1024 wide
rows = []
for tag in ['main_w078', 'main_w077', 'main_w076']:
    P = tifffile.imread(f'/tmp/fl/ink/{tag}.tif'); im = Image.fromarray(P).resize((1024, max(1, P.shape[0] * 1024 // P.shape[1])))
    rows.append(np.array(im)); rows.append(np.full((6, 1024), 255, np.uint8))
Image.fromarray(np.concatenate(rows, 0)).save(f'{od}/mosaic_main_fwd.png')
