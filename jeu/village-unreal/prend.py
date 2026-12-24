import json,urllib.request,concurrent.futures as cf,os,sys,hashlib
F=json.load(open('fichiers.json')) if os.path.exists('fichiers.json') else {}
UA={'User-Agent':'BrumevalJeu/1.0'}
def files(k):
    if k not in F: F[k]=json.load(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/'+k,headers=UA),timeout=60))
    return F[k]
def get(u,p,md5=None):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if os.path.exists(p) and (not md5 or hashlib.md5(open(p,'rb').read()).hexdigest()==md5): return 0
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=300) as r, open(p,'wb') as f:
                while (b:=r.read(1<<20)): f.write(b)
            return os.path.getsize(p)
        except Exception as e: err=e
    print('RATE',u,err); return 0
def modele(k,res='1k'):
    e=list(files(k)['blend'][res].values())[0]; d='blend/%s/'%k; J=[(e['url'],d+k+'.blend',e['md5'])]+[(i['url'],d+n,i['md5']) for n,i in e.get('include',{}).items()]; return J
if __name__=='__main__':
    J=sum((modele(*a.split(':')) for a in sys.argv[1:]),[])
    with cf.ThreadPoolExecutor(6) as x: print(sum(x.map(lambda j:get(*j),J))/1e6,'Mo')
    json.dump(F,open('fichiers.json','w'))
