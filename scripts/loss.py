import re, sys, csv
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
log, outcsv, outpng = sys.argv[1:4]
rows = []
for line in open(log):
    m = re.match(r'(\S+) step (\d+): loss = ([\d.]+), (.*)', line)
    if m:
        d = dict(time=m.group(1), step=int(m.group(2)), loss=float(m.group(3)))
        for kv in m.group(4).split(', '):
            k, v = kv.split(' = '); d[k] = float(v)
        rows.append(d)
keys = list(rows[0].keys())
with open(outcsv, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=sorted({k for r in rows for k in r}, key=lambda k: (k not in ('time','step','loss'), k))); w.writeheader(); w.writerows(rows)
plt.figure(figsize=(6, 3.5), dpi=100)
for k in ['loss', 'dense_normals', 'dense_spacing', 'sym_dirichlet', 'umbilicus']:
    if k in rows[0]: plt.plot([r['step'] for r in rows], [r[k] for r in rows], label=k, marker='.')
plt.xlabel('step'); plt.ylabel('value'); plt.legend(fontsize=7); plt.title('main fit (CPU) losses'); plt.tight_layout(); plt.savefig(outpng)
print(len(rows), 'rows')
