import sys,os,numcodecs,concurrent.futures as cf
c=numcodecs.Blosc(); bad=[]
root=sys.argv[1]
files=[os.path.join(dp,f) for dp,_,fs in os.walk(root) for f in fs if not f.startswith('.') and '/2/' in dp]
def chk(p):
    try:
        b=c.decode(open(p,'rb').read()); return None if len(b)==32768 else (p,len(b))
    except Exception as e: return (p,str(e))
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(chk,files):
        if r: bad.append(r)
print(len(files),'files',len(bad),'bad'); [print(b) for b in bad[:20]]
open('/tmp/fl/in/bad.txt','w').write('\n'.join(b[0] for b in bad))
