# usage: score.py RENDER_ZARR INK_TIF BLIND_TIF OUT_JSON   (one direction)
import sys, json, numpy as np, tifffile, zarr
from scipy.ndimage import median_filter
rz, inkf, blindf, outj = sys.argv[1:5]
ct = zarr.open(f'{rz}/0', mode='r'); mid = ct[ct.shape[0] // 2]
valid = mid > 0
def profile(P):
    P = P.astype(np.float64) / 255.0
    vr = valid.mean(0); keep = vr >= 0.5
    s = np.where(valid, P, 0).sum(0); c = valid.sum(0)
    p = s[keep] / c[keep]
    if len(p) < 700: return None, int(keep.sum())
    p = p - median_filter(p, size=2001, mode='reflect'); p = p - p.mean()
    return p, int(keep.sum())
def S(p):
    F = np.abs(np.fft.rfft(p)) ** 2; f = np.fft.rfftfreq(len(p)); F, f = F[1:], f[1:]
    per = 1 / f; band = (per >= 100) & (per <= 640)
    return float(F[band].sum() / F.sum())
def null95(p):
    nb = int(np.ceil(len(p) / 64)); blocks = [p[i * 64:(i + 1) * 64] for i in range(nb)]
    vals = []
    for i in range(200):
        o = np.random.default_rng(1000 + i).permutation(nb)
        vals.append(S(np.concatenate([blocks[j] for j in o])))
    return float(np.percentile(vals, 95))
ink = tifffile.imread(inkf); bl = tifffile.imread(blindf)
assert ink.shape == valid.shape, (ink.shape, valid.shape)
pr, ncol = profile(ink); pb, _ = profile(bl)
if pr is None:
    res = dict(error='profile shorter than 700 columns', n_cols=ncol)
else:
    sr, sb, sn = S(pr), S(pb), null95(pr)
    res = dict(S_real=sr, S_blind=sb, S_null95=sn, n_cols=ncol, n_valid_px=int(valid.sum()),
               mean_ink_real=float((ink[valid] / 255).mean()), mean_ink_blind=float((bl[valid] / 255).mean()),
               PASS=bool(sr >= 1.5 * sb and sr > sn))
json.dump(res, open(outj, 'w'), indent=1); print(json.dumps(res))
