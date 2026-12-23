import bpy, random, math
import catalogue as c
from formes import Forme
pb=0; tri=0
for nom,d in (('MUR',c.MUR),('LIBRE',c.LIBRE),('MURAL',c.MURAL),('PLAFOND',c.PLAFOND),('PETIT',c.PETIT),('SOL',c.SOL)):
    for k,a in d.items():
        m=[9]*3; M=[-9]*3; nf=0
        for g in range(6):
            F=Forme(k,g+1); a['f'](F,random.Random(g)); nf=max(nf,sum(len(f[0])-2 for f in F.f))
            for i in range(3): m[i]=min(m[i],min(v[i] for v in F.v)); M[i]=max(M[i],max(v[i] for v in F.v))
        D=a['dim']; e=.012
        if nom=='MUR': L=(-D[0]/2,D[0]/2,-D[1],0,0,D[2])
        elif nom=='LIBRE': L=(-D[0]/2,D[0]/2,-D[1]/2,D[1]/2,0,D[2])
        elif nom=='MURAL': L=(-D[0]/2,D[0]/2,-D[1],0,-.12,D[2])
        elif nom=='PLAFOND': L=(-D[0],D[0],-D[0],D[0],-D[1],0)
        else: L=(-D[0],D[0],-D[0],D[0],0,D[1])
        d2=[L[0]-m[0],M[0]-L[1],L[2]-m[1],M[1]-L[3],L[4]-m[2],M[2]-L[5]]
        if m[2] < (-.12 if nom=='MURAL' else -D[1] if nom=='PLAFOND' else 0)-.0005 and nom!='MURAL': print('   sous le sol',k,round(m[2],4))
        if max(d2)>e: pb+=1; print(nom,k,'déborde',[round(x,3) for x in d2],'|',[round(x,2) for x in (m[0],M[0],m[1],M[1],m[2],M[2])])
        if nf>2600: print('   lourd',k,nf)
print('débordements',pb)
