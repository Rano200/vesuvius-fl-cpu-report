import sys, os, json, urllib.request, urllib.error, concurrent.futures as cf, time
S3="https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com"
pre, dst, czs, cmax, outjson = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
cz0,cz1=map(int,czs.split('-'))
def get(rel, must=False):
    url=f"{S3}/{pre}/{rel}"; p=os.path.join(dst,rel)
    if os.path.exists(p): return 'ok'
    for a in range(5):
        try:
            with urllib.request.urlopen(url, timeout=60) as r: data=r.read()
            os.makedirs(os.path.dirname(p),exist_ok=True)
            open(p+'.part','wb').write(data); os.replace(p+'.part',p); return 'ok'
        except urllib.error.HTTPError as e:
            if e.code in (404,403): return 'empty'
            time.sleep(2*(a+1))
        except Exception: time.sleep(2*(a+1))
    return 'failed'
get(os.path.basename(pre) if False else 'X') if False else None
# manifest
res={}
man=get(sys.argv[6]) if len(sys.argv)>6 else None
for g in ['nx','ny','grad_mag']:
    root=f"{os.path.basename(pre).split('-lasagna')[0] and ''}"
    name=f"PHerc0358_{g}.ome.zarr" if 'PHerc0358' in pre else f"PHerc0826_{g}.ome.zarr"
    meta={k:get(f"{name}/{k}") for k in ['.zgroup','.zattrs']}
    for l in range(6): meta[f'{l}/.zarray']=get(f"{name}/{l}/.zarray")
    jobs=[f"{name}/2/{cz}/{cy}/{cx}" for cz in range(cz0,cz1+1) for cy in range(cmax+1) for cx in range(cmax+1)]
    cnt={'ok':0,'empty':0,'failed':0}
    with cf.ThreadPoolExecutor(48) as ex:
        for r in ex.map(get,jobs): cnt[r]+=1
    res[g]={'meta':meta,'chunks':cnt,'cz':[cz0,cz1],'cy_cx_max':cmax}
    print(g,cnt,flush=True)
json.dump(res,open(outjson,'w'),indent=1)
