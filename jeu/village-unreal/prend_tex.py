import sys,concurrent.futures as cf
from prend import files,get
def jobs(k,res='2k'):
    d=files(k); J=[]
    for a,n,f in (('Diffuse','diff','jpg'),('nor_gl','nor_gl','jpg'),('Rough','rough','jpg'),('Displacement','disp','png'),('AO','ao','jpg')):
        if a in d and res in d[a] and f in d[a][res]: e=d[a][res][f]; J.append((e['url'],'tex/%s/%s_%s.%s'%(k,k,n,f),e['md5']))
    return J
if __name__=='__main__':
    J=sum((jobs(k) for k in sys.argv[1:]),[]); print(sum(cf.ThreadPoolExecutor(6).map(lambda j:get(*j),J))/1e6,'Mo',len(J))
