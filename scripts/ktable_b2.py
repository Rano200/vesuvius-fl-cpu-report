import json, glob, re, collections
rows = collections.defaultdict(dict)
for f in sorted(glob.glob('/tmp/fl/scores/kb2/score_kb2_w*_*.json')):
    m = re.search(r'kb2_w(\d+)_(fwd|rev)', f); d = json.load(open(f)); rows[int(m.group(1))][m.group(2)] = d
wj = {}
for f in glob.glob('/tmp/fl/export/kb2_windings_*.json'):
    for s in json.load(open(f))['windings']:
        if s.get('window'): wj[s['winding']] = s
out = ['| winding | inside | contrast | fwd S_real / S_blind / S_null95 | rev S_real / S_blind / S_null95 | PASS |', '|---|---|---|---|---|---|']
npass = 0
for w in sorted(rows, reverse=True):
    r = rows[w]; s = wj.get(w, {})
    f = lambda d: f"{d['S_real']:.3f} / {d['S_blind']:.3f} / {d['S_null95']:.3f}" if d else '-'
    p = any(d.get('PASS') for d in r.values()); npass += p
    out.append(f"| {w} | {s.get('inside_share', float('nan')):.3f} | {s.get('on_sheet_contrast', float('nan')):.3f} | {f(r.get('fwd'))} | {f(r.get('rev'))} | {'yes' if p else 'no'} |")
print('\n'.join(out)); print(f'\nwindows scored: {len(rows)}, PASS: {npass}')
