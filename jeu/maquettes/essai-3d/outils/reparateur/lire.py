import sys, numpy as np
sys.path.insert(0,'/tmp/luth'); from glb import GLB
g=GLB(sys.argv[1]); j=g.j
p=j['meshes'][0]['primitives'][0]
P=g.lire(p['attributes']['POSITION']).astype(float); I=g.lire(p['indices']).astype(int).reshape(-1,3)
print(P.shape, I.shape)
# soudure des sommets à la même place
cle=np.round(P,5); _,inv=np.unique(cle,axis=0,return_inverse=True); inv=inv.ravel()
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
n=inv.max()+1; e=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); e=inv[e]
A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n))
nc,lab=connected_components(A,directed=False)
cnt=np.bincount(lab); print('morceaux', nc, 'tailles', sorted(cnt,reverse=True)[:40])
np.save('/tmp/rep/P.npy',P); np.save('/tmp/rep/I.npy',I); np.save('/tmp/rep/lab.npy',lab[inv])
np.save('/tmp/rep/N.npy', g.lire(p['attributes']['NORMAL']).astype(float))   # (les normales, pour mouvements.py)
