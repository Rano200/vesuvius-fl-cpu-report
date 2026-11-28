# usage: windings.py EXPORT_TIFXYZ_DIR OUT_JSON MESH_ROOT LABEL [n_main]
import sys, os, json, numpy as np
from PIL import Image
sys.path.insert(0, '/tmp/fl/villa/spiral-fitting')
from tifxyz import save_tifxyz
src, outj, meshroot, label = sys.argv[1:5]
NMAIN = 3; NEXTRA = 5; WINCOLS = 8192 // 20  # 409 grid columns ~ 8180 px
meta = json.load(open(f'{src}/meta.json'))
rng_cols = json.loads(meta['winding_column_ranges']) if isinstance(meta['winding_column_ranges'], str) else meta['winding_column_ranges']
wids = json.loads(meta['component_winding_ids']) if isinstance(meta['component_winding_ids'], str) else meta['component_winding_ids']
X = np.array(Image.open(f'{src}/x.tif')); Y = np.array(Image.open(f'{src}/y.tif')); Z = np.array(Image.open(f'{src}/z.tif'))
step = round(1 / meta['scale'][0])
# CT level 2 slab, z chunks from env CT_CZ (default '14' = base z 7168-7679); CT_ROOT, CT_SHAPE_YX for other scrolls
CZS = [int(c) for c in os.environ.get('CT_CZ', '14').split(',')]
CTR = os.environ.get('CT_ROOT', '/tmp/fl/in/ct2'); SY = int(os.environ.get('CT_SHAPE_YX', '1946'))
CZ0 = CZS[0] * 128; NZ = 128 * len(CZS); NC = (SY + 127) // 128
ct = np.zeros((NZ, SY, SY), np.uint8)
for k, cz in enumerate(CZS):
    for cy in range(NC):
        for cx in range(NC):
            p = f'{CTR}/{cz}/{cy}/{cx}'
            if os.path.exists(p):
                a = np.fromfile(p, np.uint8).reshape(128, 128, 128)
                ys, xs = cy * 128, cx * 128
                ct[k*128:(k+1)*128, ys:ys + 128, xs:xs + 128] = a[:, :min(128, SY - ys), :min(128, SY - xs)]
def ctval(z, y, x):
    zi = np.clip(np.round(z / 4).astype(int) - CZ0, 0, NZ - 1); yi = np.clip(np.round(y / 4).astype(int), 0, SY - 1); xi = np.clip(np.round(x / 4).astype(int), 0, SY - 1)
    return ct[zi, yi, xi].astype(np.float64)
um = json.load(open(os.environ.get('UMB', '/tmp/fl/in/umbilicus.json')))['control_points']
uz = np.array([p['z'] for p in um], float); uy = np.array([p['y'] for p in um], float); ux = np.array([p['x'] for p in um], float)
o = np.argsort(uz); uz, uy, ux = uz[o], uy[o], ux[o]
def umb(z): return np.interp(z, uz, uy), np.interp(z, uz, ux)
rng = np.random.default_rng(0)
stats = []; med_r = {}
for (c0, c1), w in zip(rng_cols, wids):
    x, y, z = X[:, c0:c1], Y[:, c0:c1], Z[:, c0:c1]
    valid = ~((x == -1) & (y == -1) & (z == -1))
    zz, yy, xx = z[valid], y[valid], x[valid]
    n = len(zz)
    if n == 0:
        stats.append(dict(winding=w, cols=[c0, c1], n_valid=0)); continue
    idx = rng.choice(n, min(5000, n), replace=False)
    v = ctval(zz[idx], yy[idx], xx[idx])
    by, bx = umb(zz[idx]); r = np.hypot(yy[idx] - by, xx[idx] - bx)
    med_r[w] = float(np.median(r))
    stats.append(dict(winding=w, cols=[c0, c1], n_valid=int(n), n_sampled=int(len(idx)), inside_share=float((v > 0).mean()),
                      mean_ct_surface=float(v.mean()), median_radius_vx=med_r[w],
                      cm2_valid=float(n * step * step * (9.362e-4) ** 2)))
# on-sheet contrast: offsets of +-half local spacing (median radius difference to the neighbouring windings)
for s in stats:
    w = s['winding']
    if s.get('n_valid', 0) == 0: continue
    nb = [abs(med_r[w] - med_r[k]) for k in (w - 1, w + 1) if k in med_r]
    if not nb: continue
    half = 0.5 * float(np.mean(nb)); s['half_spacing_vx'] = half
    c0, c1 = s['cols']; x, y, z = X[:, c0:c1], Y[:, c0:c1], Z[:, c0:c1]
    valid = ~((x == -1) & (y == -1) & (z == -1)); zz, yy, xx = z[valid], y[valid], x[valid]
    idx = np.random.default_rng(1).choice(len(zz), min(5000, len(zz)), replace=False); zz, yy, xx = zz[idx], yy[idx], xx[idx]
    by, bx = umb(zz); dy, dx = yy - by, xx - bx; rr = np.hypot(dy, dx) + 1e-9; dy, dx = dy / rr, dx / rr
    on = ctval(zz, yy, xx); off = 0.5 * (ctval(zz, yy + half * dy, xx + half * dx) + ctval(zz, yy - half * dy, xx - half * dx))
    s['on_sheet_contrast'] = float(on.mean() / off.mean()) if off.mean() > 0 else None
# main windings: outermost first (component order is outermost first)
elig = [s for s in stats if s.get('inside_share', 0) >= 0.90]
main = elig[:NMAIN]; extra = elig[NMAIN:NEXTRA]
def best_window(s):
    c0, c1 = s['cols']; x, y, z = X[:, c0:c1], Y[:, c0:c1], Z[:, c0:c1]
    valid = ~((x == -1) & (y == -1) & (z == -1))
    inside = np.zeros_like(valid)
    vz, vy, vx = z[valid], y[valid], x[valid]
    inside[valid] = ctval(vz, vy, vx) > 0
    ncol = c1 - c0; wc = min(WINCOLS, ncol)
    col_in = np.concatenate([[0], np.cumsum(inside.sum(0))]); col_va = np.concatenate([[0], np.cumsum(valid.sum(0))])
    best = None
    for a in range(0, ncol - wc + 1):
        ins = col_in[a + wc] - col_in[a]; va = col_va[a + wc] - col_va[a]
        sc = (ins, va)
        if best is None or sc > best[0]: best = (sc, a)
    a = best[1]; ins, va = best[0]
    return dict(win_cols=[c0 + a, c0 + a + wc], win_valid_pts=int(va), win_inside_pts=int(ins), win_inside_share=float(ins / va) if va else 0.0)
def write_mesh(s, tag):
    a, b = s['window']['win_cols']
    sub = np.stack([Z[:, a:b], Y[:, a:b], X[:, a:b]], -1).astype(np.float32)
    valid = ~np.all(sub == -1, -1)
    rows = np.where(valid.any(1))[0]; sub = sub[rows.min():rows.max() + 1]
    d = f"{meshroot}/{tag}"; os.makedirs(d, exist_ok=True)
    save_tifxyz(sub, d, 'mesh', step, 9.362, f'fl01 window {tag}')
    s['window']['mesh'] = f'{d}/mesh'; s['window']['grid_shape'] = list(sub.shape[:2]); s['window']['valid_cells'] = int((~np.all(sub == -1, -1)).sum())
force = [int(w) for w in os.environ.get('FORCE_WINDINGS', '').split(',') if w]
forced = [s for s in stats if s['winding'] in force]
if force: main, extra = [], []
for grp, lst in (('main', main), ('extra', extra), ('forced', forced)):
    for s in lst:
        s['window'] = best_window(s); s['role'] = grp
        write_mesh(s, f"{label}_w{s['winding']:03d}")
out = dict(label=label, src=src, step=step, n_windings=len(stats), total_cm2_valid=float(sum(s.get('cm2_valid', 0) for s in stats)),
           main=[s['winding'] for s in main], extra=[s['winding'] for s in extra], forced=[s['winding'] for s in forced], windings=stats,
           window_rule='409-col window maximising (#valid&inside points, #valid points) lexicographically')
json.dump(out, open(outj, 'w'), indent=1)
print('main', out['main'], 'extra', out['extra'])
for s in main + extra + forced: print(s['winding'], round(s['inside_share'], 3), s.get('on_sheet_contrast'), s['window'])
print('first 12 windings inside share:', [(s['winding'], round(s.get('inside_share', -1), 2)) for s in stats[:12]])
