# vues orthographiques du nuage de sommets (triangles remplis, ombrés), grille tous les 0,05, éventuellement coloriées par os
import numpy as np, cv2, sys, json
P=np.load(sys.argv[3]) if len(sys.argv)>3 else np.load('/tmp/rod/P.npy'); I=np.load('/tmp/rod/I.npy')
col=None
if len(sys.argv)>2: col=np.load(sys.argv[2])  # (couleur par sommet, Nx3)
S=900
def vue(nom, ax_h, ax_v, sens_h, sens_v, prof, garde=None):
    # ax_h, ax_v : axes du monde à l'horizontale / verticale de l'image ; prof : axe de profondeur (le plus grand = le plus près)
    h0,h1,v0,v1=-0.6,0.6,(-0.05 if len(sys.argv)>3 else -0.32),(0.75 if len(sys.argv)>3 else 0.32)
    W=int((h1-h0)*S); H=int((v1-v0)*S)
    img=np.full((H,W,3),(40,34,30),np.uint8); zb=np.full((H,W),-1e9)
    tri=I if garde is None else I[garde[I].all(1)]
    Q=P[tri]  # T,3,3
    hx=(Q[:,:,ax_h]*sens_h-h0)*S; vy=(v1-Q[:,:,ax_v]*sens_v)*S; d=Q[:,:,prof[0]]*prof[1]
    n=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
    lum=np.clip(np.abs(n@np.array([0.3,0.6,0.74]))*0.8+0.2,0,1)
    ordre=np.argsort(d.mean(1))
    for t in ordre:
        pts=np.stack([hx[t],vy[t]],1).astype(np.int32)
        c=(np.array([200,200,210])*lum[t]) if col is None else col[tri[t]].mean(0)*(0.5+0.5*lum[t])
        cv2.fillConvexPoly(img,pts,tuple(int(v) for v in c))
    for k in range(int(h0*20),int(h1*20)+1):
        x=int((k/20-h0)*S); cv2.line(img,(x,0),(x,H),(90,160,140) if k%2==0 else (60,90,80),1)
        if k%2==0: cv2.putText(img,'%.1f'%(k/20*sens_h),(x+2,12),0,0.35,(120,220,200),1)
    for k in range(int(v0*20),int(v1*20)+1):
        y=int((v1-k/20)*S); cv2.line(img,(0,y),(W,y),(90,160,140) if k%2==0 else (60,90,80),1)
        if k%2==0: cv2.putText(img,'%.1f'%(k/20*sens_v),(2,y-2),0,0.35,(120,220,200),1)
    cv2.putText(img,nom,(10,H-10),0,0.6,(255,255,0),1)
    return img
X=P[:,0]
out={}
out['profil_xpos']=vue('profil, cote x>0 (z vers la droite = -z ... voir axes)',2,1,-1,1,(0,1),garde=X>0.0)
out['profil_xneg']=vue('profil, cote x<0',2,1,-1,1,(0,-1),garde=X<0.0)
out['dessus']=vue('dessus (vertical = x)',2,0,-1,1,(1,1))
out['face']=vue('face (horizontal = x, vertical = y)',0,1,1,1,(2,-1))
for k,v in out.items(): cv2.imwrite('/tmp/rod/v_%s%s.png'%(k,('' if col is None else '_os')+('_d' if len(sys.argv)>3 else '')),v)
print('ok')
