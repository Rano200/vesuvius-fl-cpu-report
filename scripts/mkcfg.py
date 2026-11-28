import sys,os
S3="https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com"
pre,dst,scroll,cz0,cz1,cmax=sys.argv[1],sys.argv[2],sys.argv[3],*map(int,sys.argv[4:7])
out=open(sys.argv[7],'w')
for g in ['nx','ny','grad_mag']:
    n=f"{scroll}_{g}.ome.zarr"
    rels=[f"{n}/.zgroup",f"{n}/.zattrs"]+[f"{n}/{l}/.zarray" for l in range(6)]
    rels+=[f"{n}/2/{cz}/{cy}/{cx}" for cz in range(cz0,cz1+1) for cy in range(cmax+1) for cx in range(cmax+1)]
    for r in rels:
        p=os.path.join(dst,r)
        if os.path.exists(p): continue
        out.write(f'url = "{S3}/{pre}/{r}"\noutput = "{p}"\n')
