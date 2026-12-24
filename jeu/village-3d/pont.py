"""LE PONT (Romain, 24 décembre, 17 h 07 : « les pierres sont écartées, toutes du même espace, ça ne fait pas rustique »).
Des pavés tous différents, serrés, posés comme ils venaient, de la terre dans les joints ; des parapets en pierres sèches ; une arche aux claveaux inégaux.
Repère : v le long du pont, y en travers, z = 0 au bout du tablier."""
import math
from mathutils import Vector
from formes import Forme
from objets import nu, u, C, P, mel
import facades as FA, salir
W = 2.35; GP = ('#a89a82', '#b9ab92', '#948872', '#a08d72', '#beb29b', '#8d8373', '#9a8468', '#7f776a')
def faire(coll, LG, place, a):
    hd = lambda v: 1.15*(1-(v/LG)**2); pente = lambda v: -2.3*v/LG**2; RA = 4.9; ha = lambda v: -4.05+3.9*math.sqrt(max(0, 1-(v/RA)**2)) if abs(v) < RA else -5.4
    F = Forme('Pont'); F.peint = F.terre = True; r = F.r; o = r.uniform(0, 90)
    class S_: pass
    S_.r = r
    def pierres(z0, z1, L0, L1, pas, tailles, place_, libre, relief, pal=GP, joint=.004, rond=.32, onde=.022):
        S_.ajoute = staticmethod(lambda vs, fs, mt, tn, li: F.ajoute([place_(v) for v in vs], fs, mt, tn, li))
        for xa, xb, za, zb in FA.empiler(r, L0, L1, z0, z1, pas, tailles, libre): c = C[r.choice(pal)]; q = r.uniform(.76, 1.1)*(r.uniform(.55, .75) if r.random() < .16 else 1); FA.une_pierre(S_, xa, xb, za, zb, 0, tuple(min(1, v*q) for v in c), relief*r.uniform(.5, 1.15), o, onde, rond, joint, dedans=joint < .01 and FA.au_milieu(libre, xa, xb, za, zb, L0, L1, z0, z1))
    gros = lambda: (r.choice((3, 4, 5, 6, 7, 8, 9)), r.choice((2, 3, 3, 4, 5)))
    # le corps : la maçonnerie de dedans
    n = 26; st = [-LG+2*LG*i/n for i in range(n+1)]; V = [c for v in st for c in ((v, -W+.04, ha(v)), (v, W-.04, ha(v)), (v, W-.04, hd(v)-.09), (v, -W+.04, hd(v)-.09))]; F.ajoute(V, [[4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j] for i in range(n) for j in range(4)]+[[0, 1, 2, 3], [4*n+3, 4*n+2, 4*n+1, 4*n]], P, nu(F, '#6f6252'))
    # les joues, de chaque côté, au-dessus de l'arche ; puis les parapets, dehors et dedans
    for s in (-1, 1):
        pierres(-5.3, 1.05, -LG, LG, .062, gros, lambda v, s=s: (s*-v[0], s*(W-v[1]), v[2]), lambda x, z: z < hd(x)-.02 and (abs(x) > RA+.32 or z > -4.05+(3.9+.42)*math.sqrt(max(0, 1-(x/(RA+.42))**2))), .06, rond=.2)
        for y0, sens in ((W+.02, 1), (W-.4, -1)): pierres(-.1, .72, -LG, LG, .058, gros, (lambda v, s=s, y0=y0, sens=sens: (sens*s*-v[0], s*(y0-sens*v[1]), v[2]+hd(v[0]))), lambda x, z: True, .045, rond=.19)
        for i in range(n): v0, v1 = st[i], st[i+1]; m = (v0+v1)/2; F.bloc((m, s*(W-.19), hd(m)+.3), (v1-v0+.02, .37, .8), P, .001, (0, -math.atan(pente(m)), 0), ton=nu(F, '#a08c6c'))
        x = -LG-.06
        while x < LG:          # les grosses pierres du dessus
            l = min(r.uniform(.42, .98), LG+.06-x); m = x+l/2; F.bloc((m, s*(W-.19)+u(F, .02), hd(m)+.79+u(F, .018)), (l-.008, .56+u(F, .04), r.uniform(.15, .21)), P, .06, (u(F, .02), -math.atan(pente(m))+u(F, .02), u(F, .03)), ton=nu(F, r.choice(GP), .82, 1.08)); x += l
        b = 0; k = 0
        while b < math.pi-.01:          # l'arche : des claveaux de toutes les largeurs
            e = min(r.uniform(.1, .19), math.pi-b); e = math.pi-b if math.pi-b-e < .07 else e; m = b+e/2; q = RA+.2+u(F, .02); F.bloc((-math.cos(m)*q, s*(W-.12), -4.05+math.sin(m)*(3.9+.2)), (q*e*1.0, .46, r.uniform(.4, .52)), P, .05, (0, -(math.pi/2-m), 0), ton=nu(F, r.choice(GP), .78, 1.06)); b += e; k += 1
    n = 15; [F.bloc((-math.cos(m)*(RA-.02), y, -4.05+math.sin(m)*(3.88)), (RA*math.pi/n*1.02, .84, .16), P, .05, (0, -(math.pi/2-m), 0), ton=nu(F, r.choice(GP), .55, .85)) for m in [(i+.5)/n*math.pi for i in range(n)] for y in [-1.9+.86*j for j in range(5)]]          # le dessous de la voûte
    F.sale = dict(mode='objet', dz=-3); ob = F.objet(coll, place, a)
    # le tablier
    F = Forme('Pont - pavage'); F.peint = F.terre = True; S_.r = F.r; r2 = F.r; tailles = lambda: (r.choice((3, 3, 4, 4, 5, 6, 7)), r.choice((2, 3, 3, 4, 4, 5)))
    pierres(-W+.42, W-.42, -LG+.02, LG-.02, .078, tailles, lambda v: (v[0], v[2], hd(v[0])-v[1]+.004*math.sin(v[0]*3+v[2]*2)), lambda x, z: True, .042, joint=.012, rond=.42, onde=.055); F.objet(coll, place, a)
    F = Forme('Pont - terre'); F.peint = F.terre = True; n = 60; m = 14; vs = [(-LG+2*LG*i/n, -W+.38+(2*W-.76)*j/m, hd(-LG+2*LG*i/n)-.012+.012*math.sin(i*1.7+j*2.3)+(.035 if j in (0, m) else .012 if j in (1, m-1) else 0)) for i in range(n+1) for j in range(m+1)]; F.ajoute(vs, [[i*(m+1)+j, (i+1)*(m+1)+j, (i+1)*(m+1)+j+1, i*(m+1)+j+1] for i in range(n) for j in range(m)], 'Terre battue', .75, True); F.objet(coll, place, a); return ob
